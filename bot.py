"""
telegram-reminder-bot
----------------------
Bot Telegram che permette di impostare promemoria in linguaggio naturale
("/remind 10m Bevi acqua") e li invia automaticamente allo scadere del tempo.

Dimostra: gestione di comandi, scheduling asincrono, persistenza semplice
in memoria, parsing di input testuale dell'utente.

Setup:
    1. Crea un bot con @BotFather su Telegram e copia il token.
    2. pip install python-telegram-bot==21.*
    3. export TELEGRAM_BOT_TOKEN="il-tuo-token"
    4. python bot.py
"""

import os
import re
import logging
from datetime import timedelta

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

DURATION_PATTERN = re.compile(r"^(\d+)([smh])$")
UNITS = {"s": "seconds", "m": "minutes", "h": "hours"}


def parse_duration(token: str):
    """Converte '10m', '2h', '30s' in un timedelta. Ritorna None se non valido."""
    match = DURATION_PATTERN.match(token)
    if not match:
        return None
    value, unit = match.groups()
    return timedelta(**{UNITS[unit]: int(value)})


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Ciao! Sono il tuo bot promemoria.\n"
        "Usa: /remind <tempo> <messaggio>\n"
        "Esempio: /remind 10m Bevi un bicchiere d'acqua"
    )


async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Formato: /remind <tempo> <messaggio>  (es. /remind 30m Chiama il cliente)")
        return

    duration = parse_duration(context.args[0])
    if duration is None:
        await update.message.reply_text("Tempo non valido. Usa un formato come 10s, 5m o 2h.")
        return

    message = " ".join(context.args[1:])
    chat_id = update.effective_chat.id

    context.job_queue.run_once(
        send_reminder,
        when=duration,
        chat_id=chat_id,
        data=message,
    )
    await update.message.reply_text(f"Promemoria impostato tra {context.args[0]}: \"{message}\"")


async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    await context.bot.send_message(chat_id=job.chat_id, text=f"Promemoria: {job.data}")


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Imposta la variabile d'ambiente TELEGRAM_BOT_TOKEN prima di avviare il bot.")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("remind", remind))

    logger.info("Bot avviato, in ascolto...")
    app.run_polling()


if __name__ == "__main__":
    main()
