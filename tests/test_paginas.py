import json
import re
from pathlib import Path

import pytest

from app.filtros import com_codigo

TOPICOS = json.loads((Path(__file__).parents[1] / "app" / "dados" / "topicos.json").read_text(encoding="utf-8"))
DISPONIVEIS = [t for secao in TOPICOS["secoes"] for t in secao["topicos"] if t.get("disponivel", True)]


def test_home_lista_secoes_cards_e_trilha(cliente):
    html = cliente.get("/").get_data(as_text=True)
    assert 'id="algoritmos"' in html and 'id="estruturas"' in html
    assert html.count('class="numero"') == len(TOPICOS["trilha"])
    assert "Catalan Numbers" in html and "em breve" in html


@pytest.mark.parametrize("topico", DISPONIVEIS, ids=lambda t: t["slug"])
def test_cada_topico_abre_com_cabecalho_e_problemas(cliente, topico):
    resposta = cliente.get(f"/topicos/{topico['slug']}")
    html = resposta.get_data(as_text=True)
    assert resposta.status_code == 200
    assert f"<title>{topico['titulo']} · Guia PCUFF</title>" in html
    assert 'id="praticar"' in html and 'id="referencias"' in html


@pytest.mark.parametrize("topico", [t for t in DISPONIVEIS if t.get("subtopicos")], ids=lambda t: t["slug"])
def test_subtopicos_apontam_para_secoes_da_pagina(cliente, topico):
    html = cliente.get(f"/topicos/{topico['slug']}").get_data(as_text=True)
    padrao = r'<section id="([^"]+)">\s*<h2>(.*?)</h2>'
    secoes = {ancora: re.sub("<[^>]+>", "", h2).strip() for ancora, h2 in re.findall(padrao, html, re.S)}
    for subtopico in topico["subtopicos"]:
        assert secoes.get(subtopico["ancora"]) == subtopico["titulo"]


def test_home_traz_os_subtopicos_escondidos_para_a_busca(cliente):
    html = cliente.get("/").get_data(as_text=True)
    assert 'href="/topicos/programacao-dinamica#kadane"' in html
    assert 'data-busca-subtopico="Kadane: maior soma de subarray soma máxima" hidden>' in html
    assert html.count('<div class="subtopicos" hidden>') == sum(1 for t in DISPONIVEIS if t.get("subtopicos"))


@pytest.mark.parametrize("caminho", ["/topicos/numeros-de-catalan", "/topicos/nao-existe", "/nada"])
def test_em_breve_e_enderecos_inexistentes_dao_404(cliente, caminho):
    resposta = cliente.get(caminho)
    assert resposta.status_code == 404
    assert "Página não encontrada" in resposta.get_data(as_text=True)


def test_easter_egg_dos_baloes_existe_mas_nao_tem_link(cliente):
    resposta = cliente.get("/baloes")
    html = resposta.get_data(as_text=True)
    assert resposta.status_code == 200 and '<pcuff-baloes voltar-para="/">' in html
    assert "navbar" not in html and "Voltar para o guia" not in html  # tela inteira, só os balões
    assert "/baloes" not in cliente.get("/").get_data(as_text=True)


def test_problemas_da_equipe_aparecem_com_a_plataforma(cliente):
    html = cliente.get("/topicos/grafos").get_data(as_text=True)
    assert "Counting Rooms</a>\n          (CSES)" in html
    assert "em ordem de dificuldade" in html
    assert "Empire Strikes Back</a>\n          (Timus)" in cliente.get("/topicos/geometria").get_data(as_text=True)


def test_observacao_com_crases_vira_codigo(cliente):
    html = cliente.get("/topicos/estruturas-basicas").get_data(as_text=True)
    assert "<code>multiset</code> com <code>upper_bound</code>" in html


def test_filtro_de_crases_escapa_o_resto():
    assert str(com_codigo("<b>`x<y`</b>")) == "&lt;b&gt;<code>x&lt;y</code>&lt;/b&gt;"


def test_menu_marca_o_topico_atual(cliente):
    html = cliente.get("/topicos/fft").get_data(as_text=True)
    assert 'href="/topicos/fft"\n                      aria-current="page"' in html


def test_navegacao_da_trilha_liga_os_vizinhos(cliente):
    html = cliente.get("/topicos/busca-binaria").get_data(as_text=True)
    assert "Anterior na trilha" in html and "/topicos/estruturas-basicas" in html
    assert "Próximo na trilha" in html and "/topicos/dois-ponteiros" in html


def test_metodo_nao_permitido_usa_a_pagina_de_erro_do_site(cliente):
    resposta = cliente.get("/sair")
    assert resposta.status_code == 405
    assert "Ação não permitida" in resposta.get_data(as_text=True)
    assert "POST" in resposta.headers["Allow"]
