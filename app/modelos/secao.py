from typing import TYPE_CHECKING

from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, mapped_column, relationship, selectinload

from ..extensoes import db

if TYPE_CHECKING:
    from .topico import Topico


class Secao(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True)
    titulo: Mapped[str] = mapped_column(String(80))
    descricao: Mapped[str] = mapped_column(String(200))
    ordem: Mapped[int]

    topicos: Mapped[list["Topico"]] = relationship(back_populates="secao", order_by="Topico.ordem")

    @staticmethod
    def todas() -> list["Secao"]:
        consulta = select(Secao).order_by(Secao.ordem).options(selectinload(Secao.topicos))
        return list(db.session.scalars(consulta))
