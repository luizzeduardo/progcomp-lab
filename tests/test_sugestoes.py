import pytest
from sqlalchemy import select

from app.extensoes import db
from app.modelos import Problema, Topico

SUGESTAO = {"nome": "Labyrinth", "url": "https://cses.fi/problemset/task/1193", "observacao": "BFS numa `grade`."}


def _id_do_topico(app, slug):
    with app.app_context():
        return db.session.scalar(select(Topico.id).filter_by(slug=slug))


def _sugerir(cliente, app, **mudancas):
    dados = {**SUGESTAO, "topico": _id_do_topico(app, "grafos"), **mudancas}
    return cliente.post("/problemas/sugerir", data=dados, follow_redirects=True)


def test_sugerir_exige_login(cliente):
    resposta = cliente.get("/problemas/sugerir")
    assert resposta.status_code == 302 and "/entrar" in resposta.headers["Location"]


def test_sugestao_fica_pendente_e_nao_aparece_no_topico(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    html = _sugerir(cliente, app).get_data(as_text=True)
    assert "Sugestão enviada." in html
    assert 'data-status="pendente">Pendente</span>' in html
    assert "Labyrinth" not in cliente.get("/topicos/grafos").get_data(as_text=True)


def test_admin_aprova_e_o_problema_aparece_com_o_autor(app, cliente, criar_usuario, entrar):
    criar_usuario()
    criar_usuario(nome="Admin", email="admin@exemplo.com", admin=True)
    entrar()
    _sugerir(cliente, app)
    cliente.post("/sair")

    entrar("admin@exemplo.com")
    painel = cliente.get("/admin/sugestoes").get_data(as_text=True)
    assert "Labyrinth" in painel
    with app.app_context():
        id_sugestao = db.session.scalar(select(Problema.id).filter_by(nome="Labyrinth"))
    cliente.post(f"/admin/sugestoes/{id_sugestao}/aprovar")

    html = cliente.get("/topicos/grafos").get_data(as_text=True)
    assert "Labyrinth" in html and "Sugerido por Ana." in html
    assert "BFS numa <code>grade</code>." in html
    assert "Nenhuma sugestão esperando aprovação." in cliente.get("/admin/sugestoes").get_data(as_text=True)


def test_admin_recusa(app, cliente, criar_usuario, entrar):
    criar_usuario()
    criar_usuario(nome="Admin", email="admin@exemplo.com", admin=True)
    entrar()
    _sugerir(cliente, app)
    cliente.post("/sair")
    entrar("admin@exemplo.com")
    with app.app_context():
        id_sugestao = db.session.scalar(select(Problema.id).filter_by(nome="Labyrinth"))
    assert "recusada" in cliente.post(f"/admin/sugestoes/{id_sugestao}/recusar", follow_redirects=True).get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Problema, id_sugestao).situacao == Problema.RECUSADO
    assert "Labyrinth" not in cliente.get("/topicos/grafos").get_data(as_text=True)


def test_quem_nao_e_admin_recebe_403(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    assert cliente.get("/admin/sugestoes").status_code == 403
    assert cliente.post("/admin/sugestoes/1/aprovar").status_code == 403


@pytest.mark.parametrize(
    "url, erro",
    [
        ("javascript://cses.fi/%0aalert(1)", "Link inválido."),
        ("nao e um link", "Link inválido."),
        ("https://cses.fi/problemset/task/1192", "Esse problema já está neste tópico."),
    ],
)
def test_links_invalidos_ou_repetidos_sao_recusados(app, cliente, criar_usuario, entrar, url, erro):
    criar_usuario()
    entrar()
    assert erro in _sugerir(cliente, app, url=url).get_data(as_text=True)


def test_sugestao_do_admin_entra_aprovada(app, cliente, criar_usuario, entrar):
    criar_usuario(nome="Admin", email="admin@exemplo.com", admin=True)
    entrar("admin@exemplo.com")
    _sugerir(cliente, app)
    assert "Labyrinth" in cliente.get("/topicos/grafos").get_data(as_text=True)


def test_link_do_topico_ja_escolhe_o_topico(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    html = cliente.get("/problemas/sugerir?topico=fft").get_data(as_text=True)
    assert f'<option selected value="{_id_do_topico(app, "fft")}">FFT</option>' in html
