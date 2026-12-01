from sqlalchemy import func, select

from app.extensoes import db
from app.modelos import MudancaStatus, Problema, StatusTopico, Topico
from app.servicos.atividade import primeiro_dia
from app.tempo import hoje_em_brasilia

JSON = {"Accept": "application/json"}


def _id_do_problema(app, nome):
    with app.app_context():
        return db.session.scalar(select(Problema.id).filter_by(nome=nome))


def _quantas_trocas(app):
    with app.app_context():
        return db.session.scalar(select(func.count()).select_from(MudancaStatus))


def test_trocar_status_exige_login(cliente):
    resposta = cliente.post("/topicos/grafos/status", data={"status": "lendo"})
    assert resposta.status_code == 302 and "/entrar" in resposta.headers["Location"]


def test_trocar_status_do_topico_registra_a_troca(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    resposta = cliente.post("/topicos/grafos/status", data={"status": "lendo"}, headers=JSON)
    assert resposta.get_json() == {"status": "lendo", "rotulo": "Lendo"}
    with app.app_context():
        troca = db.session.scalar(select(MudancaStatus))
        assert (troca.de, troca.para, troca.problema_id) == ("nao-comecei", "lendo", None)
        assert db.session.scalar(select(StatusTopico.status)) == "lendo"


def test_repetir_o_mesmo_status_nao_conta_como_troca(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    problema = _id_do_problema(app, "Hotel Queries")
    for status in ["tentando", "tentando", "resolvido"]:
        cliente.post(f"/problemas/{problema}/status", data={"status": status}, headers=JSON)
    assert _quantas_trocas(app) == 2


def test_status_fora_das_opcoes_da_400(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    assert cliente.post("/topicos/grafos/status", data={"status": "resolvido"}).status_code == 400


def test_problema_pendente_nao_recebe_status(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    with app.app_context():
        topico = db.session.scalar(select(Topico).filter_by(slug="grafos"))
        pendente = Problema(topico=topico, nome="X", url="https://cses.fi/x", situacao=Problema.PENDENTE)
        db.session.add(pendente)
        db.session.commit()
        id_pendente = pendente.id
    assert cliente.post(f"/problemas/{id_pendente}/status", data={"status": "tentando"}).status_code == 404


def test_sem_javascript_o_form_volta_para_o_topico(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    resposta = cliente.post("/topicos/fft/status", data={"status": "praticando"}, follow_redirects=True)
    html = resposta.get_data(as_text=True)
    assert resposta.request.path == "/topicos/fft"
    assert "Status salvo: Praticando." in html
    assert '<option value="praticando" selected>' in html


def test_home_mostra_o_selo_so_para_o_dono(cliente, criar_usuario, entrar):
    criar_usuario()
    criar_usuario(nome="Caio", email="caio@exemplo.com")
    entrar()
    cliente.post("/topicos/grafos/status", data={"status": "concluido"}, headers=JSON)
    selo = 'class="pcuff-selo-status badge canto" data-status="concluido">Concluído</span>'
    assert selo in cliente.get("/").get_data(as_text=True)

    cliente.post("/sair")
    entrar("caio@exemplo.com")
    assert selo not in cliente.get("/").get_data(as_text=True)


def test_home_mostra_o_progresso_depois_de_sobre_o_projeto(cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    cliente.post("/topicos/grafos/status", data={"status": "concluido"}, headers=JSON)
    html = cliente.get("/").get_data(as_text=True)
    hoje = hoje_em_brasilia()
    assert html.index('id="sobre"') < html.index('id="progresso"') < html.index('id="topicos"')
    assert "1 <span class=\"de\">de 17 concluídos</span>" in html
    assert html.count("data-problemas=") == (hoje - primeiro_dia(hoje)).days + 1
    assert html.count('data-topicos="1"') == 1
    assert "0 problemas resolvidos e 1 tópico marcado como praticando / concluído." in " ".join(html.split())
    assert "Não comecei -> " in html


def test_grafico_conta_so_problemas_resolvidos_e_topicos_praticando_ou_concluidos(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar()
    problema = _id_do_problema(app, "Hotel Queries")
    cliente.post("/topicos/grafos/status", data={"status": "lendo"}, headers=JSON)
    cliente.post(f"/problemas/{problema}/status", data={"status": "tentando"}, headers=JSON)
    html = " ".join(cliente.get("/").get_data(as_text=True).split())
    assert "0 problemas resolvidos e 0 tópicos marcados" in html

    cliente.post(f"/problemas/{problema}/status", data={"status": "resolvido"}, headers=JSON)
    html = " ".join(cliente.get("/").get_data(as_text=True).split())
    assert "1 problema resolvido e 0 tópicos marcados" in html
    assert html.count('data-problemas="1"') == 1


def test_progresso_e_de_cada_um(cliente, criar_usuario, entrar):
    criar_usuario()
    criar_usuario(nome="Caio", email="caio@exemplo.com")
    entrar()
    cliente.post("/topicos/grafos/status", data={"status": "concluido"}, headers=JSON)
    cliente.post("/sair")
    entrar("caio@exemplo.com")
    html = cliente.get("/").get_data(as_text=True)
    assert "0 problemas resolvidos e 0 tópicos marcados" in " ".join(html.split())
    assert "Você ainda não marcou nenhum status." in html


def test_visitante_nao_ve_a_secao_de_progresso(cliente):
    html = cliente.get("/").get_data(as_text=True)
    assert 'id="progresso"' not in html
    assert cliente.get("/progresso").status_code == 404
