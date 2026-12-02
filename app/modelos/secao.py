from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, mapped_column, relationship, selectinload

from ..extensoes import db
from .topico import Topico


class Secao(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True)
    titulo: Mapped[str] = mapped_column(String(80))
    descricao: Mapped[str] = mapped_column(String(200))
    ordem: Mapped[int]

    topicos: Mapped[list["Topico"]] = relationship(back_populates="secao", order_by="Topico.ordem")

    @staticmethod
    def todas(com_subtopicos: bool = False) -> list["Secao"]:
        carregar = selectinload(Secao.topicos)
        if com_subtopicos:
            carregar = carregar.selectinload(Topico.subtopicos)
        consulta = select(Secao).order_by(Secao.ordem).options(carregar)
        return list(db.session.scalars(consulta))
