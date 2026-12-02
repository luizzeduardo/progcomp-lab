import logging

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensoes import db
from ..formularios import FormCadastro, FormEntrar, FormTrocarSenha
from ..modelos import Usuario
from ..servicos.limite_login import limpar_falhas, minutos_de_bloqueio, registrar_falha

bp = Blueprint("contas", __name__)
log = logging.getLogger(__name__)


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for("principal.inicio"))

    form = FormCadastro()
    if form.validate_on_submit():
        usuario = Usuario(nome=form.nome.data, email=form.email.data.lower())
        usuario.definir_senha(form.senha.data)
        db.session.add(usuario)
        db.session.commit()
        login_user(usuario)
        log.info("cadastro: usuario=%s", usuario.id)
        flash(f"Conta criada. Boas-vindas, {usuario.nome}!", "success")
        return redirect(url_for("principal.inicio"))
    return render_template("contas/cadastro.html", form=form)


@bp.route("/entrar", methods=["GET", "POST"])
def entrar():
    if current_user.is_authenticated:
        return redirect(url_for("principal.inicio"))

    form = FormEntrar()
    if form.validate_on_submit():
        email = form.email.data.lower()
        if minutos := minutos_de_bloqueio(email):
            log.warning("login bloqueado: email=%s", email)
            flash(f"Muitas senhas erradas para este e-mail. Tente de novo em {_espera(minutos)}.", "danger")
            return render_template("contas/entrar.html", form=form), 429

        usuario = Usuario.por_email(email)
        if usuario and usuario.senha_confere(form.senha.data):
            limpar_falhas(email)
            login_user(usuario, remember=form.lembrar.data)
            log.info("login: usuario=%s", usuario.id)
            return redirect(destino_seguro(request.args.get("next")))
        registrar_falha(email)
        log.warning("login falhou: email=%s", email)
        flash("E-mail ou senha incorretos.", "danger")
    return render_template("contas/entrar.html", form=form)


# A senha atual errada conta no mesmo limite do login: são 5 em 15 minutos para o e-mail da conta.
@bp.route("/conta/senha", methods=["GET", "POST"])
@login_required
def trocar_senha():
    form = FormTrocarSenha()
    if form.validate_on_submit():
        if minutos := minutos_de_bloqueio(current_user.email):
            log.warning("troca de senha bloqueada: usuario=%s", current_user.id)
            flash(f"Muitas senhas erradas para esta conta. Tente de novo em {_espera(minutos)}.", "danger")
            return render_template("contas/senha.html", form=form), 429

        if current_user.senha_confere(form.senha_atual.data):
            current_user.definir_senha(form.nova.data)
            db.session.commit()
            limpar_falhas(current_user.email)
            log.info("senha trocada: usuario=%s", current_user.id)
            flash("Senha trocada.", "success")
            return redirect(url_for("principal.inicio"))

        registrar_falha(current_user.email)
        log.warning("troca de senha com a senha atual errada: usuario=%s", current_user.id)
        form.senha_atual.errors.append("Senha atual incorreta.")
    return render_template("contas/senha.html", form=form)


@bp.post("/sair")
@login_required
def sair():
    log.info("logout: usuario=%s", current_user.id)
    logout_user()
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("principal.inicio"))


def _espera(minutos: int) -> str:
    return "1 minuto" if minutos == 1 else f"{minutos} minutos"


# Só aceita caminhos deste site: "/topicos/grafos" serve; "https://outro.site", "//outro.site" e "/\outro.site" não.
def destino_seguro(destino: str | None) -> str:
    if destino and destino.startswith("/") and not destino.startswith("//") and "\\" not in destino:
        return destino
    return url_for("principal.inicio")
