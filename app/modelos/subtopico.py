from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensoes import db

if TYPE_CHECKING:
    from .topico import Topico


# Uma seção da página do tópico que a busca da página inicial acha, com link direto pela âncora.
class Subtopico(db.Model):
    __table_args__ = (UniqueConstraint("topico_id", "ancora"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    topico_id: Mapped[int] = mapped_column(ForeignKey("topico.id"))
    ancora: Mapped[str] = mapped_column(String(60))
    titulo: Mapped[str] = mapped_column(String(120))
    palavras_chave: Mapped[list[str]] = mapped_column(JSON, default=list)
    ordem: Mapped[int]

    topico: Mapped["Topico"] = relationship(back_populates="subtopicos")

    @property
    def texto_busca(self) -> str:
        return " ".join([self.titulo, *self.palavras_chave])
