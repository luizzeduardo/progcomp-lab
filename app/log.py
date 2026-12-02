import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from time import perf_counter

from flask import Flask, Response, g, request
from flask_login import current_user

FORMATO = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configurar_log(app: Flask) -> None:
    arquivo = Path(app.config["LOG_ARQUIVO"])
    arquivo.parent.mkdir(parents=True, exist_ok=True)

    # Os módulos usam logging.getLogger(__name__) ("app.rotas.contas"...), que sobe até o app.logger ("app").
    for antigo in [h for h in app.logger.handlers if isinstance(h, RotatingFileHandler)]:
        app.logger.removeHandler(antigo)
        antigo.close()
    manipulador = RotatingFileHandler(arquivo, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    manipulador.setFormatter(logging.Formatter(FORMATO))
    app.logger.addHandler(manipulador)
    app.logger.setLevel(app.config["LOG_NIVEL"])

    @app.before_request
    def iniciar_cronometro() -> None:
        g.inicio = perf_counter()

    @app.after_request
    def registrar_requisicao(resposta: Response) -> Response:
        if request.endpoint != "static":
            duracao = (perf_counter() - g.get("inicio", perf_counter())) * 1000
            usuario = current_user.get_id() if current_user.is_authenticated else "-"
            app.logger.debug(
                "%s %s -> %s em %.0f ms (usuario=%s)",
                request.method,
                request.full_path.rstrip("?"),
                resposta.status_code,
                duracao,
                usuario,
            )
        return resposta
