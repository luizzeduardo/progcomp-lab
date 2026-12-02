from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from ..extensoes import db
from ..tempo import agora_utc
from .usuario import Usuario


# Uma linha por senha errada. O login certo apaga as do e-mail.
class TentativaLogin(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(Usuario.EMAIL_MAXIMO), index=True)
    momento: Mapped[datetime] = mapped_column(default=agora_utc)
