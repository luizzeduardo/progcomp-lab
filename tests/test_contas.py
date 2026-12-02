from datetime import timedelta

import pytest
from sqlalchemy import func, select

from app.extensoes import db
from app.modelos import MudancaStatus, Problema, StatusTopico, TentativaLogin, Topico, Usuario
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


def _trocar(cliente, atual, nova, confirmacao=None):
    dados = {"senha_atual": atual, "nova": nova, "confirmacao": confirmacao or nova}
    return cliente.post("/conta/senha", data=dados)


def test_trocar_senha_pede_login(cliente):
    resposta = cliente.get("/conta/senha")
    assert resposta.status_code == 302 and resposta.headers["Location"].startswith("/entrar")


def test_trocar_senha(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    assert 'href="/conta"' in cliente.get("/").get_data(as_text=True)
    assert 'href="/conta/senha"' in cliente.get("/conta").get_data(as_text=True)
    assert _trocar(cliente, "segredo123", "novasenha1").status_code == 302

    cliente.post("/sair")
    assert entrar().status_code == 200  # a senha antiga não serve mais
    assert entrar(senha="novasenha1").status_code == 302
    assert "INFO app.rotas.contas: senha trocada: usuario=1" in app.config["LOG_ARQUIVO"].read_text(encoding="utf-8")


def test_trocar_senha_recusa_atual_errada_nova_igual_e_confirmacao_diferente(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    assert "Senha atual incorreta." in _trocar(cliente, "errada123", "novasenha1").get_data(as_text=True)
    assert "Escolha uma senha diferente da atual." in _trocar(cliente, "segredo123", "segredo123").get_data(as_text=True)
    assert "As senhas não são iguais." in _trocar(cliente, "segredo123", "novasenha1", "outra1234").get_data(as_text=True)

    cliente.post("/sair")
    assert entrar().status_code == 302  # a senha continua a mesma


def test_senha_atual_errada_conta_no_limite_do_login(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    for _ in range(5):
        _trocar(cliente, "errada123", "novasenha1")
    resposta = _trocar(cliente, "segredo123", "novasenha1")
    assert resposta.status_code == 429
    assert "Tente de novo em 15 minutos." in resposta.get_data(as_text=True)

    cliente.post("/sair")
    assert entrar().status_code == 429


def test_minha_conta_pede_login(cliente):
    for caminho in ["/conta", "/conta/apagar"]:
        assert cliente.get(caminho).headers["Location"].startswith("/entrar")


def test_mudar_nome(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    assert 'value="Ana"' in cliente.get("/conta").get_data(as_text=True)
    assert cliente.post("/conta", data={"nome": "  Ana Clara "}).status_code == 302
    assert "Ana Clara" in cliente.get("/").get_data(as_text=True)
    assert "Campo obrigatório." in cliente.post("/conta", data={"nome": "  "}).get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Usuario, 1).nome == "Ana Clara"
    assert "INFO app.rotas.contas: nome trocado: usuario=1" in app.config["LOG_ARQUIVO"].read_text(encoding="utf-8")


def _progresso_e_sugestoes(app, id_usuario):
    with app.app_context():
        topico = db.session.scalar(select(Topico).filter_by(slug="fft"))
        for situacao in (Problema.APROVADO, Problema.PENDENTE, Problema.RECUSADO):
            url = f"https://atcoder.jp/{situacao}"
            db.session.add(Problema(topico=topico, autor_id=id_usuario, nome=situacao, url=url, situacao=situacao))
        db.session.add(StatusTopico(usuario_id=id_usuario, topico_id=topico.id, status="lendo"))
        db.session.add(MudancaStatus(usuario_id=id_usuario, topico_id=topico.id, de="nao-comecei", para="lendo"))
        db.session.commit()


def _contar(app, modelo, **filtro):
    with app.app_context():
        return db.session.scalar(select(func.count()).select_from(modelo).filter_by(**filtro))


def test_apagar_conta(app, cliente, criar_usuario, entrar):
    id_ana = criar_usuario()
    criar_usuario(nome="Bia", email="bia@exemplo.com")
    _progresso_e_sugestoes(app, id_ana)
    entrar()

    assert "Senha incorreta." in cliente.post("/conta/apagar", data={"senha": "errada123"}).get_data(as_text=True)
    assert _contar(app, Usuario) == 2

    resposta = cliente.post("/conta/apagar", data={"senha": "segredo123"})
    assert resposta.status_code == 302
    assert cliente.get("/conta").status_code == 302  # saiu da conta
    assert entrar().status_code == 200  # a conta não existe mais
    assert _contar(app, Usuario) == 1
    assert _contar(app, StatusTopico) == _contar(app, MudancaStatus) == 0
    assert _contar(app, TentativaLogin, email="ana@exemplo.com") == 1  # só a do login de agora
    with app.app_context():
        sobrou = db.session.scalars(select(Problema).where(Problema.nome.in_(["aprovado", "pendente", "recusado"]))).all()
        assert [(p.nome, p.autor_id) for p in sobrou] == [("aprovado", None)]
    assert "INFO app.rotas.contas: conta apagada: usuario=1" in app.config["LOG_ARQUIVO"].read_text(encoding="utf-8")


def test_unico_admin_nao_apaga_a_propria_conta(app, cliente, criar_usuario, entrar):
    criar_usuario(admin=True)
    entrar()
    assert "Você é o único admin." in cliente.get("/conta/apagar").get_data(as_text=True)
    cliente.post("/conta/apagar", data={"senha": "segredo123"})
    assert _contar(app, Usuario) == 1

    criar_usuario(nome="Bia", email="bia@exemplo.com", admin=True)
    assert cliente.post("/conta/apagar", data={"senha": "segredo123"}).status_code == 302
    assert _contar(app, Usuario, admin=True) == 1
