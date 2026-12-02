from datetime import datetime
from typing import TYPE_CHECKING, Optional
from urllib.parse import urlsplit

from sqlalchemy import ForeignKey, String, UniqueConstraint, func, select
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensoes import db
from ..tempo import agora_utc

if TYPE_CHECKING:
    from .topico import Topico
    from .usuario import Usuario

PLATAFORMAS = {
    "cses.fi": "CSES",
    "atcoder.jp": "AtCoder",
    "judge.yosupo.jp": "Library Checker",
    "open.kattis.com": "Kattis",
    "usaco.org": "USACO",
    "codeforces.com": "Codeforces",
    "judge.beecrowd.com": "beecrowd",
    "spoj.com": "SPOJ",
    "leetcode.com": "LeetCode",
    "olimpiada.ic.unicamp.br": "OBI",
    "acm.timus.ru": "Timus",
}


class Problema(db.Model):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    RECUSADO = "recusado"

    NOME_MAXIMO = 100
    URL_MAXIMA = 300
    OBSERVACAO_MAXIMA = 200

    __table_args__ = (UniqueConstraint("topico_id", "url"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    topico_id: Mapped[int] = mapped_column(ForeignKey("topico.id"))
    autor_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    nome: Mapped[str] = mapped_column(String(NOME_MAXIMO))
    url: Mapped[str] = mapped_column(String(URL_MAXIMA))
    observacao: Mapped[str | None] = mapped_column(String(OBSERVACAO_MAXIMA))
    ordem: Mapped[int | None]
    situacao: Mapped[str] = mapped_column(String(10), default=APROVADO)
    criado_em: Mapped[datetime] = mapped_column(default=agora_utc)

    topico: Mapped["Topico"] = relationship(back_populates="problemas")
    autor: Mapped[Optional["Usuario"]] = relationship(back_populates="sugestoes")

    @property
    def plataforma(self) -> str:
        dominio = (urlsplit(self.url).hostname or "").removeprefix("www.")
        return PLATAFORMAS.get(dominio, dominio)

    @staticmethod
    def aprovados(topico) -> list["Problema"]:
        # Primeiro a lista da equipe, na ordem do arquivo; depois as sugestões, das mais antigas às mais novas.
        consulta = (
            select(Problema)
            .filter_by(topico=topico, situacao=Problema.APROVADO)
            .order_by(Problema.ordem.is_(None), Problema.ordem, Problema.criado_em)
        )
        return list(db.session.scalars(consulta))

    @staticmethod
    def pendentes() -> list["Problema"]:
        consulta = select(Problema).filter_by(situacao=Problema.PENDENTE).order_by(Problema.criado_em)
        return list(db.session.scalars(consulta))

    @staticmethod
    def quantos_pendentes() -> int:
        return db.session.scalar(select(func.count()).select_from(Problema).filter_by(situacao=Problema.PENDENTE))

    @staticmethod
    def do_autor(usuario) -> list["Problema"]:
        consulta = select(Problema).filter_by(autor=usuario).order_by(Problema.criado_em.desc())
        return list(db.session.scalars(consulta))

    @staticmethod
    def existe(topico_id: int, url: str) -> bool:
        return db.session.scalar(select(Problema.id).filter_by(topico_id=topico_id, url=url)) is not None
