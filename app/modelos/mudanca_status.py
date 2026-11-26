from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensoes import db
from ..tempo import agora_utc
from .status import StatusProblema, StatusTopico

if TYPE_CHECKING:
    from .problema import Problema
    from .topico import Topico


# Uma linha por troca de status: é o histórico que o gráfico de atividade conta.
class MudancaStatus(db.Model):
    __table_args__ = (Index("ix_mudanca_usuario_momento", "usuario_id", "momento"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    momento: Mapped[datetime] = mapped_column(default=agora_utc)
    topico_id: Mapped[int] = mapped_column(ForeignKey("topico.id"))
    problema_id: Mapped[int | None] = mapped_column(ForeignKey("problema.id"))
    de: Mapped[str] = mapped_column(String(20))
    para: Mapped[str] = mapped_column(String(20))

    topico: Mapped["Topico"] = relationship()
    problema: Mapped[Optional["Problema"]] = relationship()

    @property
    def alvo(self) -> str:
        return self.problema.nome if self.problema else self.topico.titulo

    @property
    def rotulo_de(self) -> str:
        return self._opcoes()[self.de]

    @property
    def rotulo_para(self) -> str:
        return self._opcoes()[self.para]

    def _opcoes(self) -> dict[str, str]:
        return StatusProblema.OPCOES if self.problema_id else StatusTopico.OPCOES
