import json
from pathlib import Path

from sqlalchemy import select

from ..extensoes import db
from ..modelos import Problema, Secao, Subtopico, Topico

DADOS = Path(__file__).resolve().parent.parent / "dados"


# Devolve quantos tópicos e quantos problemas da equipe carregou.
def carregar_conteudo() -> tuple[int, int]:
    """Carrega (ou atualiza) o conteúdo de app/dados/, sem mexer em contas, status ou sugestões."""
    topicos = _carregar_topicos(_ler("topicos.json"))
    quantidade = _carregar_problemas(_ler("problemas.json"), topicos)
    db.session.commit()
    return len(topicos), quantidade


def _ler(nome: str) -> dict:
    return json.loads((DADOS / nome).read_text(encoding="utf-8"))


def _carregar_topicos(dados: dict) -> dict[str, Topico]:
    secoes = {secao.slug: secao for secao in db.session.scalars(select(Secao))}
    topicos = {topico.slug: topico for topico in db.session.scalars(select(Topico))}

    for ordem, dados_secao in enumerate(dados["secoes"], start=1):
        secao = secoes.get(dados_secao["slug"]) or Secao(slug=dados_secao["slug"])
        secao.titulo = dados_secao["titulo"]
        secao.descricao = dados_secao["descricao"]
        secao.ordem = ordem
        db.session.add(secao)

        for ordem_topico, dados_topico in enumerate(dados_secao["topicos"], start=1):
            topico = topicos.get(dados_topico["slug"]) or Topico(slug=dados_topico["slug"])
            _preencher_topico(topico, secao, ordem_topico, dados_topico)
            topicos[topico.slug] = topico

    _carregar_trilha(dados["trilha"], topicos)
    return topicos


def _preencher_topico(topico: Topico, secao: Secao, ordem: int, dados: dict) -> None:
    topico.secao = secao
    topico.titulo = dados["titulo"]
    topico.resumo = dados["resumo"]
    topico.icone = dados["icone"]
    topico.palavras_chave = dados["palavras_chave"]
    topico.disponivel = dados.get("disponivel", True)
    topico.ordem = ordem
    _carregar_subtopicos(topico, dados.get("subtopicos", []))
    db.session.add(topico)


def _carregar_subtopicos(topico: Topico, lista: list[dict]) -> None:
    # Os que saíram do arquivo são apagados (delete-orphan); os outros são atualizados pela âncora.
    existentes = {subtopico.ancora: subtopico for subtopico in topico.subtopicos}
    novos = []
    for ordem, dados in enumerate(lista, start=1):
        subtopico = existentes.get(dados["ancora"]) or Subtopico(ancora=dados["ancora"])
        subtopico.titulo = dados["titulo"]
        subtopico.palavras_chave = dados.get("palavras_chave", [])
        subtopico.ordem = ordem
        novos.append(subtopico)
    topico.subtopicos = novos


# Um tópico que saiu da trilha no arquivo também sai dela no banco.
def _carregar_trilha(etapas: list[dict], topicos: dict[str, Topico]) -> None:
    for topico in topicos.values():
        topico.ordem_trilha = topico.motivo_trilha = None
    for posicao, etapa in enumerate(etapas, start=1):
        topico = topicos[etapa["topico"]]
        topico.ordem_trilha = posicao
        topico.motivo_trilha = etapa["motivo"]


def _carregar_problemas(dados: dict, topicos: dict[str, Topico]) -> int:
    db.session.flush()  # os tópicos novos ganham id
    existentes = {(problema.topico_id, problema.url): problema for problema in db.session.scalars(select(Problema))}

    quantidade = 0
    for slug, lista in dados.items():
        topico = topicos[slug]
        for ordem, dados_problema in enumerate(lista, start=1):
            problema = existentes.get((topico.id, dados_problema["url"])) or Problema(
                topico=topico, url=dados_problema["url"]
            )
            problema.nome = dados_problema["nome"]
            problema.observacao = dados_problema.get("observacao")
            problema.ordem = ordem
            problema.situacao = Problema.APROVADO
            db.session.add(problema)
            quantidade += 1
    return quantidade
