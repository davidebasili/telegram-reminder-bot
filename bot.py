"""
telegram-reminder-bot
----------------------
Bot Telegram per impostare promemoria con una sintassi semplice
("/remind 1h30m Chiama il cliente") e riceverli allo scadere del tempo.

Comandi: /start, /help, /remind, /list, /cancel

Setup:
    1. Crea un bot con @BotFather su Telegram e copia il token.
    2. pip install -r requirements.txt
    3. export TELEGRAM_BOT_TOKEN="il-tuo-token"
    4. python bot.py
"""

from __future__ import annotations

import logging
import os
import re
from datetime import datetime, timedelta, timezone

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# Accetta combinazioni come "45s", "10m", "2h", "1d", "1h30m", "2d4h"
DURATION_PATTERN = re.compile(r"^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$")
MAX_DURATION = timedelta(days=30)
MAX_REMINDERS_PER_CHAT = 20

HELP_TEXT = (
    "Comandi disponibili:\n"
    "/remind <tempo> <messaggio> — imposta un promemoria\n"
    "    es. /remind 10m Bevi acqua\n"
    "    es. /remind 1h30m Chiama il cliente\n"
    "/list — mostra i promemoria attivi\n"
    "/cancel <numero> — annulla un promemoria (il numero è quello di /list)\n"
    "/help — mostra questo messaggio\n\n"
    "Unità di tempo: d (giorni), h (ore), m (minuti), s (secondi). Massimo 30 giorni."
)


def parse_duration(token: str) -> timedelta | None:
    """Converte '10m', '2h', '1h30m', '1d' in un timedelta. Ritorna None se non valido o zero."""
    match = DURATION_PATTERN.match(token.strip().lower())
    if not match or not any(match.groups()):
        return None
    days, hours, minutes, seconds = (int(g) if g else 0 for g in match.groups())
    delta = timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
    return delta if delta > timedelta(0) else None


def format_duration(delta: timedelta) -> str:
    """Rappresentazione leggibile di una durata, es. '1h 30m'."""
    total = int(delta.total_seconds())
    if total <= 0:
        return "ora"
    parts = []
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60), ("s", 1)):
        value, total = divmod(total, size)
        if value:
            parts.append(f"{value}{unit}")
    return " ".join(parts)


def chat_jobs(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Promemoria ancora attivi per una chat, ordinati per scadenza."""
    jobs = [j for j in context.job_queue.jobs() if j.chat_id == chat_id and not j.removed]
    return sorted(jobs, key=lambda j: j.next_t or datetime.max.replace(tzinfo=timezone.utc))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ciao! Sono il tuo bot promemoria.\n\n" + HELP_TEXT)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)


async def remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text("Formato: /remind <tempo> <messaggio>  (es. /remind 30m Chiama il cliente)")
        return

    duration = parse_duration(context.args[0])
    if duration is None:
        await update.message.reply_text("Tempo non valido. Usa un formato come 10s, 5m, 2h o 1h30m.")
        return
    if duration > MAX_DURATION:
        await update.message.reply_text("Posso ricordarti le cose al massimo tra 30 giorni.")
        return

    chat_id = update.effective_chat.id
    if len(chat_jobs(context, chat_id)) >= MAX_REMINDERS_PER_CHAT:
        await update.message.reply_text(f"Hai già {MAX_REMINDERS_PER_CHAT} promemoria attivi. Annullane uno con /cancel.")
        return

    message = " ".join(context.args[1:])
    context.job_queue.run_once(send_reminder, when=duration, chat_id=chat_id, data=message)
    await update.message.reply_text(f"Fatto! Ti ricorderò \"{message}\" tra {format_duration(duration)}.")


async def list_reminders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    jobs = chat_jobs(context, update.effective_chat.id)
    if not jobs:
        await update.message.reply_text("Nessun promemoria attivo.")
        return
    now = datetime.now(timezone.utc)
    lines = [f"{i}. {job.data} — tra {format_duration(job.next_t - now)}" for i, job in enumerate(jobs, start=1)]
    await update.message.reply_text("Promemoria attivi:\n" + "\n".join(lines))


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    jobs = chat_jobs(context, update.effective_chat.id)
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Formato: /cancel <numero>  (guarda i numeri con /list)")
        return
    index = int(context.args[0])
    if not 1 <= index <= len(jobs):
        await update.message.reply_text("Numero non valido. Usa /list per vedere i promemoria attivi.")
        return
    job = jobs[index - 1]
    job.schedule_removal()
    await update.message.reply_text(f"Annullato: \"{job.data}\"")


async def send_reminder(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    await context.bot.send_message(chat_id=job.chat_id, text=f"⏰ Promemoria: {job.data}")


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Imposta la variabile d'ambiente TELEGRAM_BOT_TOKEN prima di avviare il bot.")

    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("remind", remind))
    app.add_handler(CommandHandler("list", list_reminders))
    app.add_handler(CommandHandler("cancel", cancel))

    logger.info("Bot avviato, in ascolto...")
    app.run_polling()


if __name__ == "__main__":
    main()
