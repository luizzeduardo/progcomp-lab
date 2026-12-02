from datetime import timedelta
from math import ceil

from sqlalchemy import delete, select

from ..extensoes import db
from ..modelos import TentativaLogin
from ..tempo import agora_utc

MAX_FALHAS = 5
JANELA = timedelta(minutes=15)


def minutos_de_bloqueio(email: str) -> int:
    """0 se o e-mail pode tentar entrar; senão, quantos minutos faltam para liberar."""
    agora = agora_utc()
    consulta = (
        select(TentativaLogin.momento)
        .where(TentativaLogin.email == email, TentativaLogin.momento > agora - JANELA)
        .order_by(TentativaLogin.momento.desc())
        .limit(MAX_FALHAS)
    )
    falhas = db.session.scalars(consulta).all()
    if len(falhas) < MAX_FALHAS:
        return 0
    return ceil((falhas[-1] + JANELA - agora).total_seconds() / 60)


def registrar_falha(email: str) -> None:
    # Aproveita para apagar as falhas que já saíram da janela.
    db.session.execute(delete(TentativaLogin).where(TentativaLogin.momento <= agora_utc() - JANELA))
    db.session.add(TentativaLogin(email=email))
    db.session.commit()


def limpar_falhas(email: str) -> None:
    db.session.execute(delete(TentativaLogin).where(TentativaLogin.email == email))
    db.session.commit()
