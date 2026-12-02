import logging

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue
from flask_login import current_user, login_required, login_user, logout_user

from ..extensoes import db
from ..formularios import FormApagarConta, FormCadastro, FormEntrar, FormNome, FormTrocarSenha
from ..modelos import Usuario
from ..servicos.contas import apagar_conta
from ..servicos.limite_login import limpar_falhas, minutos_de_bloqueio, registrar_falha

bp = Blueprint("contas", __name__)
log = logging.getLogger(__name__)


@bp.route("/cadastro", methods=["GET", "POST"])
def cadastro() -> ResponseReturnValue:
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
def entrar() -> ResponseReturnValue:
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


@bp.route("/conta", methods=["GET", "POST"])
@login_required
def conta() -> ResponseReturnValue:
    form = FormNome(nome=current_user.nome)
    if form.validate_on_submit():
        if form.nome.data != current_user.nome:
            current_user.nome = form.nome.data
            db.session.commit()
            log.info("nome trocado: usuario=%s", current_user.id)
        flash("Nome salvo.", "success")
        return redirect(url_for("contas.conta"))
    return render_template("contas/conta.html", form=form)


@bp.route("/conta/senha", methods=["GET", "POST"])
@login_required
def trocar_senha() -> ResponseReturnValue:
    form = FormTrocarSenha()
    if form.validate_on_submit():
        if _minutos_de_bloqueio_da_conta("troca de senha"):
            return render_template("contas/senha.html", form=form), 429

        if current_user.senha_confere(form.senha_atual.data):
            current_user.definir_senha(form.nova.data)
            db.session.commit()
            limpar_falhas(current_user.email)
            log.info("senha trocada: usuario=%s", current_user.id)
            flash("Senha trocada.", "success")
            return redirect(url_for("contas.conta"))

        _senha_errada(form.senha_atual, "Senha atual incorreta.", "troca de senha")
    return render_template("contas/senha.html", form=form)


@bp.route("/conta/apagar", methods=["GET", "POST"])
@login_required
def apagar() -> ResponseReturnValue:
    # Sem nenhum admin, ninguém aprova sugestões: o último admin não pode apagar a própria conta.
    unico_admin = current_user.admin and Usuario.quantos_admins() == 1
    form = FormApagarConta()
    if not unico_admin and form.validate_on_submit():
        if _minutos_de_bloqueio_da_conta("exclusão da conta"):
            return render_template("contas/apagar.html", form=form, unico_admin=unico_admin), 429

        if current_user.senha_confere(form.senha.data):
            usuario = current_user._get_current_object()
            logout_user()
            apagar_conta(usuario)
            log.info("conta apagada: usuario=%s", usuario.id)
            flash("Sua conta foi apagada.", "info")
            return redirect(url_for("principal.inicio"))

        _senha_errada(form.senha, "Senha incorreta.", "exclusão da conta")
    return render_template("contas/apagar.html", form=form, unico_admin=unico_admin)


@bp.post("/sair")
@login_required
def sair() -> ResponseReturnValue:
    log.info("logout: usuario=%s", current_user.id)
    logout_user()
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("principal.inicio"))


def _espera(minutos: int) -> str:
    return "1 minuto" if minutos == 1 else f"{minutos} minutos"


# Senha errada com a conta aberta conta no mesmo limite do login: 5 em 15 minutos para o e-mail da conta.
def _minutos_de_bloqueio_da_conta(acao: str) -> int:
    minutos = minutos_de_bloqueio(current_user.email)
    if minutos:
        log.warning("%s bloqueada: usuario=%s", acao, current_user.id)
        flash(f"Muitas senhas erradas para esta conta. Tente de novo em {_espera(minutos)}.", "danger")
    return minutos


def _senha_errada(campo, mensagem: str, acao: str) -> None:
    registrar_falha(current_user.email)
    log.warning("%s com a senha errada: usuario=%s", acao, current_user.id)
    campo.errors.append(mensagem)


# Só aceita caminhos deste site: "/topicos/grafos" serve; "https://outro.site", "//outro.site" e "/\outro.site" não.
def destino_seguro(destino: str | None) -> str:
    if destino and destino.startswith("/") and not destino.startswith("//") and "\\" not in destino:
        return destino
    return url_for("principal.inicio")
