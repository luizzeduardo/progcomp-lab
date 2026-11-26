from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from ..extensoes import db
from ..tempo import agora_utc


# Sem registro, vale o PADRAO (a primeira opção). AVANCOS são os status que contam no gráfico de atividade.
class StatusTopico(db.Model):
    OPCOES = {"nao-comecei": "Não comecei", "lendo": "Lendo", "praticando": "Praticando", "concluido": "Concluído"}
    PADRAO = "nao-comecei"
    AVANCOS = ("praticando", "concluido")

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), primary_key=True)
    topico_id: Mapped[int] = mapped_column(ForeignKey("topico.id"), primary_key=True)
    status: Mapped[str] = mapped_column(String(20))
    atualizado_em: Mapped[datetime] = mapped_column(default=agora_utc, onupdate=agora_utc)


class StatusProblema(db.Model):
    OPCOES = {"nao-tentei": "Não tentei", "tentando": "Tentando", "resolvido": "Resolvido", "revisar": "Revisar"}
    PADRAO = "nao-tentei"
    AVANCOS = ("resolvido",)

    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"), primary_key=True)
    problema_id: Mapped[int] = mapped_column(ForeignKey("problema.id"), primary_key=True)
    status: Mapped[str] = mapped_column(String(20))
    atualizado_em: Mapped[datetime] = mapped_column(default=agora_utc, onupdate=agora_utc)
