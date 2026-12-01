from datetime import timedelta

import pytest
from sqlalchemy import func, select

from app.extensoes import db
from app.modelos import TentativaLogin, Usuario
from app.tempo import agora_utc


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


def test_login_bloqueado_depois_de_cinco_senhas_erradas(app, cliente, criar_usuario, entrar):
    criar_usuario()
    for _ in range(5):
        assert "E-mail ou senha incorretos." in entrar(senha="errada123").get_data(as_text=True)

    resposta = entrar()
    assert resposta.status_code == 429
    assert "Tente de novo em 15 minutos." in resposta.get_data(as_text=True)
    assert cliente.get("/problemas/sugerir").status_code == 302
    assert "login bloqueado: email=ana@exemplo.com" in app.config["LOG_ARQUIVO"].read_text(encoding="utf-8")


def test_bloqueio_vale_so_para_o_email_e_tambem_sem_conta(cliente, criar_usuario, entrar):
    criar_usuario()
    for _ in range(5):
        entrar(email="ninguem@exemplo.com", senha="errada123")
    assert entrar(email="NINGUEM@exemplo.com", senha="errada123").status_code == 429
    assert entrar().status_code == 302


def test_login_certo_zera_as_falhas(cliente, criar_usuario, entrar):
    criar_usuario()
    for _ in range(4):
        entrar(senha="errada123")
    assert entrar().status_code == 302
    cliente.post("/sair")
    for _ in range(4):
        entrar(senha="errada123")
    assert entrar().status_code == 302


def test_bloqueio_acaba_quando_a_janela_passa(app, criar_usuario, entrar):
    criar_usuario()
    with app.app_context():
        antigo = agora_utc() - timedelta(minutes=16)
        db.session.add_all(TentativaLogin(email="ana@exemplo.com", momento=antigo) for _ in range(5))
        db.session.commit()

    entrar(email="outra@exemplo.com", senha="errada123")
    assert entrar().status_code == 302
    with app.app_context():
        assert db.session.scalar(select(func.count()).select_from(TentativaLogin)) == 1
