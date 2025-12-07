from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import httpx
import os
import re
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import feedparser
from urllib.parse import quote, urlencode

app = FastAPI(title="Stock News Finder")

# Carica API key da variabile d'ambiente (opzionali per fonti aggiuntive)
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")
BING_API_KEY = os.getenv("BING_API_KEY", "")

# Monta file statici e templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


async def fetch_yahoo_finance_news(symbol: str) -> list:
    """Cerca notizie reali da Yahoo Finance usando web scraping"""
    articles = []
    try:
        url = f"https://finance.yahoo.com/quote/{symbol.upper()}/news"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        async with httpx.AsyncClient(follow_redirects=True, timeout=15.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            html = response.text
            
            soup = BeautifulSoup(html, 'lxml')
            
            # Cerca notizie nella pagina Yahoo Finance
            news_items = soup.find_all('li', class_='js-stream-content')
            if not news_items:
                # Prova un altro selettore
                news_items = soup.find_all('div', {'data-module': 'StreamItem'})
            
            for item in news_items[:20]:  # Limita a 20 articoli
                try:
                    title_elem = item.find('h3') or item.find('h4') or item.find('a', class_=re.compile('title'))
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    if not title:
                        continue
                    
                    link_elem = item.find('a', href=True)
                    url_article = ""
                    if link_elem:
                        url_article = link_elem.get('href', '')
                        if url_article and not url_article.startswith('http'):
                            url_article = f"https://finance.yahoo.com{url_article}"
                    
                    desc_elem = item.find('p') or item.find('div', class_=re.compile('summary|description'))
                    description = desc_elem.get_text(strip=True) if desc_elem else ""
                    
                    source_elem = item.find('span', class_=re.compile('provider|source')) or item.find('div', class_=re.compile('provider'))
                    source = source_elem.get_text(strip=True) if source_elem else "Yahoo Finance"
                    
                    date_elem = item.find('time') or item.find('span', class_=re.compile('time|date'))
                    date_str = ""
                    if date_elem:
                        date_str = date_elem.get('datetime', '') or date_elem.get_text(strip=True)
                    
                    img_elem = item.find('img', src=True)
                    image = img_elem.get('src', '') if img_elem else ""
                    
                    articles.append({
                        "title": title,
                        "description": description[:500] if description else "",
                        "url": url_article,
                        "source": source,
                        "publishedAt": date_str or datetime.now().isoformat(),
                        "image": image
                    })
                except Exception as e:
                    continue
                    
    except Exception as e:
        print(f"Error fetching Yahoo Finance news: {e}")
    
    return articles


async def fetch_google_news_rss(symbol: str) -> list:
    """Cerca notizie usando Google News RSS feed"""
    articles = []
    try:
        query = f"{symbol} stock"
        url = f"https://news.google.com/rss/search?q={quote(query)}&hl=en-US&gl=US&ceid=US:en"
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            feed = feedparser.parse(response.text)
            
            for entry in feed.entries[:15]:  # Limita a 15 articoli
                try:
                    # Google News RSS ha un formato specifico
                    published = ""
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published = datetime(*entry.published_parsed[:6]).isoformat()
                    elif hasattr(entry, 'published'):
                        published = entry.published
                    
                    source = "Google News"
                    if hasattr(entry, 'source') and entry.source:
                        source = entry.source.get('title', 'Google News')
                    
                    articles.append({
                        "title": entry.title,
                        "description": entry.get('summary', '')[:500],
                        "url": entry.link,
                        "source": source,
                        "publishedAt": published or datetime.now().isoformat(),
                        "image": ""
                    })
                except Exception as e:
                    continue
                    
    except Exception as e:
        print(f"Error fetching Google News RSS: {e}")
    
    return articles


async def fetch_bing_news_search(symbol: str) -> list:
    """Cerca notizie usando Bing News Search API (opzionale, richiede API key)"""
    articles = []
    
    if not BING_API_KEY:
        return articles
    
    try:
        url = "https://api.bing.microsoft.com/v7.0/news/search"
        headers = {
            "Ocp-Apim-Subscription-Key": BING_API_KEY
        }
        params = {
            "q": f"{symbol} stock news",
            "count": 20,
            "mkt": "en-US",
            "freshness": "Day"
        }
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "value" in data:
                for item in data["value"]:
                    articles.append({
                        "title": item.get("name", ""),
                        "description": item.get("description", ""),
                        "url": item.get("url", ""),
                        "source": item.get("provider", [{}])[0].get("name", "Unknown") if item.get("provider") else "Unknown",
                        "publishedAt": item.get("datePublished", datetime.now().isoformat()),
                        "image": item.get("image", {}).get("thumbnail", {}).get("content", "") if item.get("image") else ""
                    })
                    
    except Exception as e:
        print(f"Error fetching Bing News: {e}")
    
    return articles


async def fetch_alphavantage_news(symbol: str) -> list:
    """Cerca notizie usando Alpha Vantage API (opzionale)"""
    articles = []
    
    if not ALPHA_VANTAGE_API_KEY:
        return articles
    
    try:
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "NEWS_SENTIMENT",
            "tickers": symbol.upper(),
            "apikey": ALPHA_VANTAGE_API_KEY,
            "limit": 20
        }
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "feed" in data and not data.get("Information"):  # Evita messaggi di errore API
                for item in data["feed"]:
                    articles.append({
                        "title": item.get("title", "No title"),
                        "description": item.get("summary", ""),
                        "url": item.get("url", ""),
                        "source": item.get("source", "Unknown"),
                        "publishedAt": item.get("time_published", ""),
                        "image": item.get("banner_image", ""),
                        "sentiment": item.get("overall_sentiment_label", "")
                    })
                    
    except Exception as e:
        print(f"Error fetching Alpha Vantage news: {e}")
    
    return articles


async def fetch_newsapi_news(symbol: str) -> list:
    """Cerca notizie usando NewsAPI (opzionale)"""
    articles = []
    
    if not NEWS_API_KEY:
        return articles
    
    try:
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": f"{symbol} stock OR {symbol} share OR {symbol} company",
            "sortBy": "publishedAt",
            "language": "en",
            "pageSize": 20,
            "apiKey": NEWS_API_KEY
        }
        
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get("status") == "ok":
                for article in data.get("articles", []):
                    articles.append({
                        "title": article.get("title", "No title"),
                        "description": article.get("description", ""),
                        "url": article.get("url", ""),
                        "source": article.get("source", {}).get("name", "Unknown"),
                        "publishedAt": article.get("publishedAt", ""),
                        "image": article.get("urlToImage", "")
                    })
                    
    except Exception as e:
        print(f"Error fetching NewsAPI news: {e}")
    
    return articles


def remove_duplicates(articles: list) -> list:
    """Rimuove articoli duplicati basati sul titolo"""
    seen = set()
    unique_articles = []
    
    for article in articles:
        title_lower = article["title"].lower().strip()
        # Crea una chiave unica basata sul titolo
        title_key = re.sub(r'[^\w\s]', '', title_lower)[:50]
        
        if title_key not in seen:
            seen.add(title_key)
            unique_articles.append(article)
    
    return unique_articles


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Pagina principale"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/news/{symbol}")
async def get_stock_news(symbol: str):
    """API endpoint per cercare notizie reali su una stock"""
    if not symbol:
        raise HTTPException(status_code=400, detail="Stock symbol is required")
    
    symbol = symbol.upper().strip()
    all_articles = []
    
    # Cerca notizie da multiple fonti reali in parallelo
    import asyncio
    
    # Fonti gratuite che funzionano sempre
    tasks = [
        fetch_google_news_rss(symbol),
        fetch_yahoo_finance_news(symbol),
    ]
    
    # Fonti opzionali con API keys
    if ALPHA_VANTAGE_API_KEY:
        tasks.append(fetch_alphavantage_news(symbol))
    if NEWS_API_KEY:
        tasks.append(fetch_newsapi_news(symbol))
    if BING_API_KEY:
        tasks.append(fetch_bing_news_search(symbol))
    
    # Esegui tutte le richieste in parallelo
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Combina tutti i risultati
    for result in results:
        if isinstance(result, list):
            all_articles.extend(result)
        elif isinstance(result, Exception):
            print(f"Error in parallel fetch: {result}")
    
    # Rimuovi duplicati
    all_articles = remove_duplicates(all_articles)
    
    # Ordina per data (più recenti prima)
    try:
        all_articles.sort(key=lambda x: x.get("publishedAt", ""), reverse=True)
    except:
        pass
    
    # Limita a 30 articoli totali
    all_articles = all_articles[:30]
    
    if not all_articles:
        raise HTTPException(
            status_code=404, 
            detail=f"Nessuna notizia trovata per {symbol}. Prova con un altro simbolo stock."
        )
    
    return {
        "symbol": symbol,
        "count": len(all_articles),
        "articles": all_articles
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
