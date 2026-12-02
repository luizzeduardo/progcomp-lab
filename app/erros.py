import logging
from http import HTTPStatus

from flask import Flask, render_template, request
from flask.typing import ResponseReturnValue
from flask_login import current_user
from werkzeug.exceptions import HTTPException

from .extensoes import db

log = logging.getLogger(__name__)

PAGINAS = {
    400: ("Pedido inválido", "O formulário expirou ou chegou incompleto. Volte, recarregue a página e tente de novo."),
    403: ("Acesso negado", "Esta página é só para administradores."),
    404: ("Página não encontrada", "O endereço não existe ou o tópico ainda não foi publicado."),
    405: ("Ação não permitida", "Este endereço só funciona pelo botão da página, como o Sair do menu."),
    500: ("Erro no servidor", "Algo deu errado do nosso lado. O erro ficou registrado no log."),
}


def registrar_erros(app: Flask) -> None:
    for codigo in PAGINAS:
        app.register_error_handler(codigo, pagina_de_erro)


# O Flask já registra o traceback das exceções no app.logger antes de chamar o tratamento da 500.
def pagina_de_erro(erro: HTTPException) -> ResponseReturnValue:
    codigo = erro.code if erro.code in PAGINAS else 500
    if codigo == HTTPStatus.FORBIDDEN:
        log.warning("403 em %s (usuario=%s)", request.path, current_user.get_id())
    elif codigo == HTTPStatus.INTERNAL_SERVER_ERROR:
        db.session.rollback()
    titulo, mensagem = PAGINAS[codigo]
    # get_headers() mantém o cabeçalho Allow, que a resposta 405 precisa ter.
    return render_template("erro.html", codigo=codigo, titulo=titulo, mensagem=mensagem), codigo, erro.get_headers()
