import json
import logging
from pathlib import Path

import click
from flask.cli import with_appcontext
from sqlalchemy import select

from .extensoes import db
from .modelos import Problema, Secao, Subtopico, Topico, Usuario

DADOS = Path(__file__).parent / "dados"
log = logging.getLogger(__name__)


@click.command("iniciar-banco")
@with_appcontext
def iniciar_banco():
    """Cria as tabelas e carrega (ou atualiza) seções, tópicos, trilha e problemas de app/dados/."""
    db.create_all()
    topicos = _carregar_topicos(_ler("topicos.json"))
    quantidade = _carregar_problemas(_ler("problemas.json"), topicos)
    db.session.commit()

    mensagem = f"Banco pronto: {len(topicos)} tópicos e {quantidade} problemas da equipe."
    log.info(mensagem)
    click.echo(mensagem)


@click.command("criar-admin")
@click.option("--nome", prompt="Nome")
@click.option("--email", prompt="E-mail")
@click.password_option("--senha", prompt="Senha", confirmation_prompt="Repita a senha")
@with_appcontext
def criar_admin(nome, email, senha):
    """Cria uma conta de admin, ou transforma em admin a conta que já usa esse e-mail (e troca a senha dela)."""
    if len(senha) < 8:
        raise click.BadParameter("a senha precisa de pelo menos 8 caracteres.", param_hint="--senha")

    usuario = Usuario.por_email(email) or Usuario(email=email.strip().lower())
    usuario.nome = nome.strip()
    usuario.definir_senha(senha)
    usuario.admin = True
    db.session.add(usuario)
    db.session.commit()

    log.info("admin: usuario=%s", usuario.id)
    click.echo(f"{usuario.email} agora é admin.")


def _ler(nome: str) -> dict:
    return json.loads((DADOS / nome).read_text(encoding="utf-8"))


def _carregar_topicos(dados: dict) -> dict[str, Topico]:
    secoes = {secao.slug: secao for secao in db.session.scalars(select(Secao))}
    topicos = {topico.slug: topico for topico in db.session.scalars(select(Topico))}

    for topico in topicos.values():
        topico.ordem_trilha = topico.motivo_trilha = None

    for ordem, dados_secao in enumerate(dados["secoes"], start=1):
        secao = secoes.get(dados_secao["slug"]) or Secao(slug=dados_secao["slug"])
        secao.titulo = dados_secao["titulo"]
        secao.descricao = dados_secao["descricao"]
        secao.ordem = ordem
        db.session.add(secao)

        for ordem_topico, dados_topico in enumerate(dados_secao["topicos"], start=1):
            topico = topicos.get(dados_topico["slug"]) or Topico(slug=dados_topico["slug"])
            topico.secao = secao
            topico.titulo = dados_topico["titulo"]
            topico.resumo = dados_topico["resumo"]
            topico.icone = dados_topico["icone"]
            topico.palavras_chave = dados_topico["palavras_chave"]
            topico.disponivel = dados_topico.get("disponivel", True)
            topico.ordem = ordem_topico
            _carregar_subtopicos(topico, dados_topico.get("subtopicos", []))
            db.session.add(topico)
            topicos[topico.slug] = topico

    for posicao, etapa in enumerate(dados["trilha"], start=1):
        topico = topicos[etapa["topico"]]
        topico.ordem_trilha = posicao
        topico.motivo_trilha = etapa["motivo"]

    return topicos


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
