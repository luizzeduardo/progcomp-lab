from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, String, select
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensoes import db

if TYPE_CHECKING:
    from .problema import Problema
    from .secao import Secao
    from .subtopico import Subtopico


class Topico(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True)
    titulo: Mapped[str] = mapped_column(String(80))
    resumo: Mapped[str] = mapped_column(String(200))
    icone: Mapped[str] = mapped_column(String(40))
    palavras_chave: Mapped[list[str]] = mapped_column(JSON, default=list)
    disponivel: Mapped[bool] = mapped_column(default=True)
    ordem: Mapped[int]
    secao_id: Mapped[int] = mapped_column(ForeignKey("secao.id"))
    ordem_trilha: Mapped[int | None]
    motivo_trilha: Mapped[str | None] = mapped_column(String(200))

    secao: Mapped["Secao"] = relationship(back_populates="topicos")
    problemas: Mapped[list["Problema"]] = relationship(back_populates="topico")
    subtopicos: Mapped[list["Subtopico"]] = relationship(
        back_populates="topico", order_by="Subtopico.ordem", cascade="all, delete-orphan"
    )

    @property
    def texto_busca(self) -> str:
        return " ".join([self.titulo, self.resumo, *self.palavras_chave])

    @staticmethod
    def disponivel_ou_404(slug: str) -> "Topico":
        return db.first_or_404(select(Topico).filter_by(slug=slug, disponivel=True))

    @staticmethod
    def trilha() -> list["Topico"]:
        consulta = (
            select(Topico)
            .where(Topico.ordem_trilha.is_not(None), Topico.disponivel)
            .order_by(Topico.ordem_trilha)
        )
        return list(db.session.scalars(consulta))

    def vizinhos_na_trilha(self) -> tuple["Topico | None", "Topico | None"]:
        etapas = Topico.trilha()
        if self not in etapas:
            return None, None
        i = etapas.index(self)
        anterior = etapas[i - 1] if i > 0 else None
        proximo = etapas[i + 1] if i + 1 < len(etapas) else None
        return anterior, proximo
