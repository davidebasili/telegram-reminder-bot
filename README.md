# telegram-reminder-bot

Bot Telegram che imposta promemoria in linguaggio semplice: `/remind 10m Bevi acqua`, `/remind 2h Chiama il cliente`. Allo scadere del tempo il bot invia automaticamente il messaggio.

Progetto personale — dimostra un caso d'uso molto richiesto da piccole attività e privati: notifiche/promemoria automatici senza dover controllare manualmente.

## Stack
- Python 3
- `python-telegram-bot` (v21, API asincrona + job queue per lo scheduling)

## Setup
```bash
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="il-tuo-token"   # ottenuto da @BotFather su Telegram
python bot.py
```

## Comandi
- `/start` — messaggio di benvenuto e istruzioni
- `/remind <tempo> <messaggio>` — imposta un promemoria (tempo in formato `10s`, `5m`, `2h`)

## Cosa dimostra
- Gestione di comandi e input testuale dell'utente (parsing, validazione)
- Scheduling asincrono di task (job queue)
- Codice facilmente estendibile: persistenza su database, promemoria ricorrenti, gruppi invece di chat singole

## Possibili estensioni (idee per un cliente vero)
- Promemoria ricorrenti (ogni giorno alla stessa ora)
- Collegamento a Google Calendar
- Versione multi-utente con salvataggio su database
