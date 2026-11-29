import logging

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensoes import db
from ..modelos import Problema

bp = Blueprint("admin", __name__, url_prefix="/admin")
log = logging.getLogger(__name__)


@bp.before_request
@login_required
def exigir_admin():
    if not current_user.admin:
        abort(403)


@bp.app_context_processor
def sugestoes_pendentes():
    if current_user.is_authenticated and current_user.admin:
        return {"sugestoes_pendentes": Problema.quantos_pendentes()}
    return {}


@bp.get("/sugestoes")
def sugestoes():
    return render_template("admin/sugestoes.html", pendentes=Problema.pendentes())


@bp.post("/sugestoes/<int:id>/aprovar")
def aprovar(id):
    return _decidir(id, Problema.APROVADO, "aprovada")


@bp.post("/sugestoes/<int:id>/recusar")
def recusar(id):
    return _decidir(id, Problema.RECUSADO, "recusada")


def _decidir(id: int, situacao: str, palavra: str):
    problema = db.first_or_404(select(Problema).filter_by(id=id, situacao=Problema.PENDENTE))
    problema.situacao = situacao
    db.session.commit()
    log.info("sugestão %s: problema=%s admin=%s", palavra, problema.id, current_user.id)
    flash(f"Sugestão \"{problema.nome}\" {palavra}.", "success")
    return redirect(url_for("admin.sugestoes"))
