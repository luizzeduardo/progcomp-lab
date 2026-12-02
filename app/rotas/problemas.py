import logging

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensoes import db
from ..formularios import FormSugestao
from ..modelos import Problema, Topico

bp = Blueprint("problemas", __name__, url_prefix="/problemas")
log = logging.getLogger(__name__)


@bp.route("/sugerir", methods=["GET", "POST"])
@login_required
def sugerir() -> ResponseReturnValue:
    form = FormSugestao()
    if request.method == "GET":
        topico = db.session.scalar(select(Topico).filter_by(slug=request.args.get("topico"), disponivel=True))
        if topico:
            form.topico.data = topico.id

    if form.validate_on_submit():
        problema = Problema(
            topico_id=form.topico.data,
            autor=current_user,
            nome=form.nome.data,
            url=form.url.data,
            observacao=form.observacao.data or None,
            situacao=Problema.APROVADO if current_user.admin else Problema.PENDENTE,
        )
        db.session.add(problema)
        db.session.commit()
        log.info(
            "sugestão: problema=%s topico=%s usuario=%s situacao=%s",
            problema.id,
            problema.topico.slug,
            current_user.id,
            problema.situacao,
        )
        if problema.situacao == Problema.APROVADO:
            flash(f"\"{problema.nome}\" já está em {problema.topico.titulo}.", "success")
        else:
            flash("Sugestão enviada. Ela aparece no tópico depois que o admin aprovar.", "success")
        return redirect(url_for("problemas.sugerir"))

    return render_template("problemas/sugerir.html", form=form, minhas=Problema.do_autor(current_user))
