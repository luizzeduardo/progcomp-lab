from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)

login = LoginManager()
login.login_view = "contas.entrar"
login.login_message = "Entre na sua conta para continuar."
login.login_message_category = "info"

csrf = CSRFProtect()
