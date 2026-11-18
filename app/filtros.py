import re
from datetime import datetime

from flask import Flask
from markupsafe import Markup, escape

from .tempo import para_brasilia

CRASES = re.compile(r"`([^`]+)`")


# Escapa o texto inteiro antes; só então `trecho` vira <code>trecho</code>.
def com_codigo(texto: str) -> Markup:
    return Markup(CRASES.sub(r"<code>\1</code>", str(escape(texto))))


def data_hora(momento_utc: datetime) -> str:
    return para_brasilia(momento_utc).strftime("%d/%m/%Y %H:%M")


def registrar_filtros(app: Flask) -> None:
    app.add_template_filter(com_codigo, "codigo")
    app.add_template_filter(data_hora)
