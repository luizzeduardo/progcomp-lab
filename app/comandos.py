import logging

import click
from flask.cli import with_appcontext

from .extensoes import db
from .modelos import Usuario
from .servicos.carga import carregar_conteudo

log = logging.getLogger(__name__)


@click.command("iniciar-banco")
@with_appcontext
def iniciar_banco() -> None:
    """Cria as tabelas e carrega (ou atualiza) o conteúdo de app/dados/."""
    db.create_all()
    topicos, problemas = carregar_conteudo()

    mensagem = f"Banco pronto: {topicos} tópicos e {problemas} problemas da equipe."
    log.info(mensagem)
    click.echo(mensagem)


@click.command("criar-admin")
@click.option("--nome", prompt="Nome")
@click.option("--email", prompt="E-mail")
@click.password_option("--senha", prompt="Senha", confirmation_prompt="Repita a senha")
@with_appcontext
def criar_admin(nome: str, email: str, senha: str) -> None:
    """Cria uma conta de admin, ou transforma em admin a conta que já usa esse e-mail (e troca a senha dela)."""
    if not Usuario.SENHA_MINIMA <= len(senha) <= Usuario.SENHA_MAXIMA:
        raise click.BadParameter(Usuario.REGRA_DA_SENHA, param_hint="--senha")

    usuario = Usuario.por_email(email) or Usuario(email=email.strip().lower())
    usuario.nome = nome.strip()
    usuario.definir_senha(senha)
    usuario.admin = True
    db.session.add(usuario)
    db.session.commit()

    log.info("admin: usuario=%s", usuario.id)
    click.echo(f"{usuario.email} agora é admin.")
