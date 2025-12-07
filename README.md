# 📈 Stock News Finder

Un'applicazione web containerizzata per cercare e visualizzare le ultime notizie su qualsiasi stock azionaria.

## ✨ Caratteristiche

- 🔍 Cerca notizie **REALI** online su qualsiasi simbolo stock (es: AAPL, TSLA, MSFT)
- 🌐 Usa multiple fonti reali: Google News RSS, Yahoo Finance, e altre
- 📰 Visualizza notizie con titolo, descrizione, fonte e data
- 🎨 Interfaccia web moderna e responsive
- 🐳 Completamente containerizzata con Docker
- 🚀 Facile da avviare e usare - **funziona subito senza configurazione!**

## 🚀 Avvio Rapido

### Prerequisiti

- Docker e Docker Compose installati sul tuo sistema

### Opzione 1: Con Docker Compose (Consigliato)

1. Clona o scarica questo repository

2. Avvia l'applicazione:
```bash
docker-compose up --build
```

3. Apri il browser e vai su: **http://localhost:8000**

### Opzione 2: Con Docker

1. Costruisci l'immagine:
```bash
docker build -t stock-news-finder .
```

2. Avvia il container:
```bash
docker run -p 8000:8000 stock-news-finder
```

3. Apri il browser e vai su: **http://localhost:8000**

## 🌐 Fonti di Notizie

L'applicazione cerca notizie **reali online** da multiple fonti:

- **Google News RSS** - Funziona sempre, senza API key
- **Yahoo Finance** - Web scraping di notizie finanziarie reali
- **Alpha Vantage** - API professionale (opzionale, richiede API key gratuita)
- **NewsAPI** - Aggregatore di notizie (opzionale, richiede API key gratuita)
- **Bing News Search** - Ricerca notizie (opzionale, richiede API key)

**L'app funziona immediatamente senza configurazione** usando Google News RSS e Yahoo Finance!

## 🔑 API Keys (Opzionale - per più fonti)

Per avere ancora più notizie da fonti aggiuntive, puoi configurare:

### NewsAPI (Gratuita)
1. Registrati su [newsapi.org](https://newsapi.org/)
2. Ottieni la tua API key gratuita
3. Aggiungi al file `.env` o come variabile d'ambiente:
```
NEWS_API_KEY=your_api_key_here
```

### Alpha Vantage (Gratuita)
1. Registrati su [alphavantage.co](https://www.alphavantage.co/support/#api-key)
2. Ottieni la tua API key gratuita
3. Aggiungi al file `.env` o come variabile d'ambiente:
```
ALPHA_VANTAGE_API_KEY=your_api_key_here
```

### Con Docker Compose e API Keys

Crea un file `.env` nella root del progetto:
```
NEWS_API_KEY=your_news_api_key
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
```

Poi avvia con:
```bash
docker-compose up --build
```

## 📖 Come Usare

1. Apri il browser su http://localhost:8000
2. Inserisci il simbolo della stock (es: AAPL, TSLA, GOOGL)
3. Clicca su "Cerca Notizie"
4. Visualizza le ultime notizie relative alla stock

## 🛠️ Tecnologie Utilizzate

- **Backend**: FastAPI (Python)
- **Frontend**: HTML, CSS, JavaScript vanilla
- **Containerizzazione**: Docker & Docker Compose
- **Web Scraping**: BeautifulSoup4, lxml
- **RSS Feeds**: feedparser
- **HTTP Client**: httpx
- **Fonti Real-time**: Google News RSS, Yahoo Finance, Alpha Vantage, NewsAPI

## 📁 Struttura del Progetto

```
.
├── app.py                 # Applicazione FastAPI principale
├── requirements.txt       # Dipendenze Python
├── Dockerfile            # Configurazione Docker
├── docker-compose.yml    # Configurazione Docker Compose
├── templates/            # Template HTML
│   └── index.html
├── static/               # File statici (CSS, JS)
│   └── style.css
└── README.md            # Questo file
```

## 🛑 Arresto

Per fermare l'applicazione:
```bash
docker-compose down
```

Oppure se hai usato Docker direttamente:
```bash
docker stop stock-news-finder
```

## 📝 Note

- ✅ L'applicazione usa **dati reali online** da Google News RSS e Yahoo Finance - funziona subito senza configurazione!
- 🔑 Le API keys sono opzionali e aggiungono solo più fonti di notizie
- ⚡ Le richieste vengono eseguite in parallelo per massima velocità
- 🔄 Rimuove automaticamente articoli duplicati
- 📊 Le API keys gratuite hanno limiti di richieste giornaliere
- 🚀 Per produzione, considera di implementare caching e rate limiting

## 🤝 Contribuire

Sentiti libero di aprire issue o pull request per migliorare l'applicazione!

## 📄 Licenza

Questo progetto è open source e disponibile per uso personale e educativo.

