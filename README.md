# telegram-reminder-bot

[![CI](https://github.com/davidebasili/telegram-reminder-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/davidebasili/telegram-reminder-bot/actions/workflows/ci.yml)

Bot Telegram per impostare promemoria con una sintassi semplice: `/remind 10m Bevi acqua`, `/remind 1h30m Chiama il cliente`. Allo scadere del tempo il bot invia il messaggio in chat.

Dimostra un caso d'uso molto richiesto da piccole attività e privati: notifiche automatiche senza dover controllare niente a mano.

## Esempio di conversazione
```
Tu:  /remind 1h30m Chiama il cliente
Bot: Fatto! Ti ricorderò "Chiama il cliente" tra 1h 30m.
Tu:  /remind 10m Bevi acqua
Tu:  /list
Bot: Promemoria attivi:
     1. Bevi acqua — tra 9m 58s
     2. Chiama il cliente — tra 1h 29m 50s
Tu:  /cancel 1
Bot: Annullato: "Bevi acqua"
     ...
Bot: ⏰ Promemoria: Chiama il cliente
```

## Comandi
| Comando | Cosa fa |
|---|---|
| `/start`, `/help` | Benvenuto e istruzioni |
| `/remind <tempo> <messaggio>` | Imposta un promemoria. Tempo: `30s`, `10m`, `2h`, `1d` o combinazioni come `1h30m` (max 30 giorni) |
| `/list` | Mostra i promemoria attivi, ordinati per scadenza |
| `/cancel <numero>` | Annulla un promemoria usando il numero di `/list` |

## Stack
- Python 3.10+
- [`python-telegram-bot`](https://python-telegram-bot.org/) v21 (API asincrona + JobQueue per lo scheduling)
- `pytest` + `pytest-asyncio`, GitHub Actions

## Setup
```bash
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="il-tuo-token"   # ottenuto da @BotFather su Telegram
python bot.py
```

## Test
```bash
pip install -r requirements-dev.txt
pytest -q
```
I test coprono il parsing delle durate e gli handler dei comandi, usando oggetti finti al posto di Telegram: girano offline in meno di un secondo.

## Cosa dimostra
- Gestione di comandi e input dell'utente (parsing con regex, validazione, limiti)
- Scheduling asincrono di task con JobQueue
- Handler testati senza dipendere dalla rete
- Codice facile da estendere

## Possibili estensioni
- Salvataggio dei promemoria su database, così sopravvivono al riavvio
- Promemoria ricorrenti (ogni giorno alla stessa ora)
- Orari assoluti (`/remind 18:30 ...`) e collegamento a Google Calendar

## Licenza
MIT
