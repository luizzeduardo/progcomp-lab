from datetime import UTC, date, datetime, time
from zoneinfo import ZoneInfo

BRASILIA = ZoneInfo("America/Sao_Paulo")


# O SQLite não guarda fuso: o banco fica com o horário UTC sem fuso.
def agora_utc() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def para_brasilia(momento_utc: datetime) -> datetime:
    return momento_utc.replace(tzinfo=UTC).astimezone(BRASILIA)


def hoje_em_brasilia() -> date:
    return datetime.now(BRASILIA).date()


def inicio_do_dia_utc(dia: date) -> datetime:
    return datetime.combine(dia, time.min, BRASILIA).astimezone(UTC).replace(tzinfo=None)
