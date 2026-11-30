import pytest
from sqlalchemy import select

from app.extensoes import db
from app.modelos import Usuario


def test_cadastro_cria_a_conta_e_ja_entra(app, cliente):
    resposta = cliente.post(
        "/cadastro",
        data={"nome": "Bia", "email": " Bia@Exemplo.com ", "senha": "segredo123", "confirmacao": "segredo123"},
    )
    assert resposta.status_code == 302
    assert "Bia" in cliente.get("/").get_data(as_text=True)
    with app.app_context():
        usuario = db.session.scalar(select(Usuario))
        assert usuario.email == "bia@exemplo.com" and not usuario.admin
        assert usuario.senha_hash != "segredo123"


def test_cadastro_recusa_email_repetido(cliente, criar_usuario):
    criar_usuario()
    resposta = cliente.post(
        "/cadastro",
        data={"nome": "Outra", "email": "ANA@exemplo.com", "senha": "segredo123", "confirmacao": "segredo123"},
    )
    assert "Já existe uma conta com esse e-mail." in resposta.get_data(as_text=True)


def test_cadastro_recusa_senhas_diferentes_e_curtas(cliente):
    html = cliente.post(
        "/cadastro", data={"nome": "Bia", "email": "bia@exemplo.com", "senha": "curta", "confirmacao": "outra"}
    ).get_data(as_text=True)
    assert "As senhas não são iguais." in html
    assert "Use uma senha de 8 a 128 caracteres." in html


def test_entrar_com_senha_errada(cliente, criar_usuario, entrar):
    criar_usuario()
    resposta = entrar(senha="errada123")
    assert resposta.status_code == 200
    assert "E-mail ou senha incorretos." in resposta.get_data(as_text=True)


def test_entrar_volta_para_o_caminho_interno_pedido(cliente, criar_usuario):
    criar_usuario()
    resposta = cliente.post("/entrar?next=/problemas/sugerir", data={"email": "ana@exemplo.com", "senha": "segredo123"})
    assert resposta.headers["Location"] == "/problemas/sugerir"


@pytest.mark.parametrize("destino", ["https://outro.site", "//outro.site", "/\\outro.site"])
def test_entrar_ignora_destino_externo(cliente, criar_usuario, destino):
    criar_usuario()
    resposta = cliente.post("/entrar", query_string={"next": destino}, data={"email": "ana@exemplo.com", "senha": "segredo123"})
    assert resposta.headers["Location"] == "/"


def test_sair_so_por_post(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    assert cliente.get("/sair").status_code == 405
    assert cliente.post("/sair").status_code == 302
    assert cliente.get("/problemas/sugerir").status_code == 302


def test_cookies_de_login_so_por_https_quando_configurado(app, cliente, criar_usuario):
    criar_usuario()
    app.config.update(SESSION_COOKIE_SECURE=True, REMEMBER_COOKIE_SECURE=True)
    resposta = cliente.post("/entrar", data={"email": "ana@exemplo.com", "senha": "segredo123", "lembrar": "y"})
    cookies = resposta.headers.getlist("Set-Cookie")
    assert any(c.startswith("session=") and "Secure" in c for c in cookies)
    assert any(c.startswith("remember_token=") and "Secure" in c for c in cookies)
