import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent

load_dotenv(RAIZ / ".env")


class Config:
    SITE_NOME = "Guia PCUFF"
    SITE_SLOGAN = "Guia de Estudos da Equipe de Programação Competitiva da UFF"

    SECRET_KEY = os.getenv("SECRET_KEY")
    # Caminho relativo: o Flask-SQLAlchemy cria o arquivo dentro de instance/.
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///guia-pcuff.db")

    LOG_NIVEL = os.getenv("LOG_NIVEL", "INFO")
    LOG_ARQUIVO = RAIZ / "logs" / "guia-pcuff.log"

    # Com COOKIE_SEGURO=1 (no servidor, que usa HTTPS), os cookies de login só viajam por HTTPS.
    SESSION_COOKIE_SECURE = REMEMBER_COOKIE_SECURE = os.getenv("COOKIE_SEGURO") == "1"

    WTF_I18N_ENABLED = False
    WTF_CSRF_TIME_LIMIT = None
