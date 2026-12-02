from pathlib import Path

from flask import Flask

from .comandos import criar_admin, iniciar_banco
from .config import Config
from .erros import registrar_erros
from .extensoes import csrf, db, login
from .filtros import registrar_filtros
from .log import configurar_log
from .rotas import admin, contas, principal, problemas, progresso


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(config or {})
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Defina SECRET_KEY no arquivo .env (veja o .env.example).")
    Path(app.instance_path).mkdir(exist_ok=True)

    configurar_log(app)
    db.init_app(app)
    login.init_app(app)
    csrf.init_app(app)

    for rotas in (principal, contas, progresso, problemas, admin):
        app.register_blueprint(rotas.bp)
    registrar_erros(app)
    registrar_filtros(app)
    app.cli.add_command(iniciar_banco)
    app.cli.add_command(criar_admin)
    return app
