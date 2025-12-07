# 🐳 Guida Setup Docker

## Problema: Docker Desktop non è in esecuzione

Se vedi l'errore:
```
unable to get image '...': error during connect: Get "http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/..."
```

Significa che **Docker Desktop non è in esecuzione**.

## ✅ Soluzione Rapida

### 1. Avvia Docker Desktop

- Cerca "Docker Desktop" nel menu Start di Windows
- Apri Docker Desktop
- Attendi che l'icona della balena nella tray (accanto all'orologio) diventi verde
- Verifica che dica "Docker Desktop is running"

### 2. Verifica che Docker funzioni

Apri PowerShell e prova:
```powershell
docker --version
docker ps
```

Se questi comandi funzionano, Docker è pronto!

### 3. Riavvia il build

```powershell
docker-compose up --build
```

## 🔧 Docker Desktop non installato?

1. Scarica Docker Desktop: https://www.docker.com/products/docker-desktop/
2. Installa Docker Desktop
3. Riavvia il computer
4. Apri Docker Desktop e aspetta che finisca l'installazione iniziale
5. Procedi con il passo 3 sopra

## ⚠️ Note Importanti

- Docker Desktop deve essere **sempre in esecuzione** per usare i comandi Docker
- La prima volta che avvii Docker Desktop potrebbe richiedere alcuni minuti
- Assicurati che Docker Desktop sia completamente avviato prima di eseguire `docker-compose`

## 🆘 Ancora problemi?

Se dopo aver avviato Docker Desktop continui ad avere problemi:

1. Riavvia Docker Desktop (clic destro sull'icona → Restart)
2. Verifica che Windows non stia bloccando Docker Desktop
3. Controlla che Docker Desktop sia aggiornato all'ultima versione

