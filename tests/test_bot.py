from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

import bot


@pytest.mark.parametrize("token, expected", [
    ("30s", timedelta(seconds=30)),
    ("10m", timedelta(minutes=10)),
    ("2h", timedelta(hours=2)),
    ("1d", timedelta(days=1)),
    ("1h30m", timedelta(hours=1, minutes=30)),
    ("2d4h", timedelta(days=2, hours=4)),
    ("1H30M", timedelta(hours=1, minutes=30)),
])
def test_parse_duration_valide(token, expected):
    assert bot.parse_duration(token) == expected


@pytest.mark.parametrize("token", ["", "abc", "10", "m10", "0m", "1x", "1m1h", "-5m"])
def test_parse_duration_non_valide(token):
    assert bot.parse_duration(token) is None


@pytest.mark.parametrize("delta, text", [
    (timedelta(seconds=45), "45s"),
    (timedelta(hours=1, minutes=30), "1h 30m"),
    (timedelta(days=2, seconds=5), "2d 5s"),
    (timedelta(0), "ora"),
])
def test_format_duration(delta, text):
    assert bot.format_duration(delta) == text


# --- test degli handler con oggetti finti (nessuna connessione a Telegram) ---

class FakeMessage:
    def __init__(self):
        self.replies = []

    async def reply_text(self, text):
        self.replies.append(text)


class FakeJob:
    def __init__(self, data, chat_id, when):
        self.data, self.chat_id, self.removed = data, chat_id, False
        self.next_t = datetime.now(timezone.utc) + when

    def schedule_removal(self):
        self.removed = True


class FakeJobQueue:
    def __init__(self):
        self._jobs = []

    def run_once(self, callback, when, chat_id, data):
        self._jobs.append(FakeJob(data, chat_id, when))

    def jobs(self):
        return tuple(self._jobs)


def make(args, chat_id=1, queue=None):
    msg = FakeMessage()
    update = SimpleNamespace(message=msg, effective_chat=SimpleNamespace(id=chat_id))
    context = SimpleNamespace(args=args, job_queue=queue or FakeJobQueue())
    return update, context, msg


async def test_remind_programma_il_job():
    update, context, msg = make(["1h30m", "Chiama", "il", "cliente"])
    await bot.remind(update, context)
    (job,) = context.job_queue.jobs()
    assert job.data == "Chiama il cliente"
    assert "1h 30m" in msg.replies[0]


async def test_remind_rifiuta_tempo_non_valido():
    update, context, msg = make(["domani", "ciao"])
    await bot.remind(update, context)
    assert context.job_queue.jobs() == ()
    assert "non valido" in msg.replies[0]


async def test_remind_rifiuta_oltre_30_giorni():
    update, context, msg = make(["31d", "ciao"])
    await bot.remind(update, context)
    assert context.job_queue.jobs() == ()


async def test_list_e_cancel():
    queue = FakeJobQueue()
    for args in (["2h", "Secondo"], ["10m", "Primo"]):
        await bot.remind(*make(args, queue=queue)[:2])
    queue.run_once(None, timedelta(minutes=1), chat_id=99, data="Altra chat")

    update, context, msg = make([], queue=queue)
    await bot.list_reminders(update, context)
    text = msg.replies[0]
    assert text.index("Primo") < text.index("Secondo")  # ordinati per scadenza
    assert "Altra chat" not in text

    update, context, msg = make(["1"], queue=queue)
    await bot.cancel(update, context)
    assert "Primo" in msg.replies[0]
    assert [j.data for j in bot.chat_jobs(context, 1)] == ["Secondo"]


async def test_cancel_numero_non_valido():
    update, context, msg = make(["5"])
    await bot.cancel(update, context)
    assert "non valido" in msg.replies[0]
