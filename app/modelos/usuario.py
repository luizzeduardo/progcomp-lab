from datetime import datetime
from typing import TYPE_CHECKING

from flask_login import UserMixin
from sqlalchemy import String, func, select
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensoes import db, login
from ..tempo import agora_utc

if TYPE_CHECKING:
    from .problema import Problema


class Usuario(UserMixin, db.Model):
    NOME_MAXIMO = 60
    EMAIL_MAXIMO = 120
    SENHA_MINIMA = 8
    SENHA_MAXIMA = 128
    REGRA_DA_SENHA = f"Use uma senha de {SENHA_MINIMA} a {SENHA_MAXIMA} caracteres."

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(NOME_MAXIMO))
    email: Mapped[str] = mapped_column(String(EMAIL_MAXIMO), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(256))
    admin: Mapped[bool] = mapped_column(default=False)
    criado_em: Mapped[datetime] = mapped_column(default=agora_utc)

    sugestoes: Mapped[list["Problema"]] = relationship(back_populates="autor")

    def definir_senha(self, senha: str) -> None:
        self.senha_hash = generate_password_hash(senha)

    def senha_confere(self, senha: str) -> bool:
        return check_password_hash(self.senha_hash, senha)

    @staticmethod
    def por_email(email: str) -> "Usuario | None":
        return db.session.scalar(select(Usuario).filter_by(email=email.strip().lower()))

    @staticmethod
    def quantos_admins() -> int:
        return db.session.scalar(select(func.count()).select_from(Usuario).filter_by(admin=True))


@login.user_loader
def carregar_usuario(id_usuario: str) -> Usuario | None:
    return db.session.get(Usuario, int(id_usuario))
