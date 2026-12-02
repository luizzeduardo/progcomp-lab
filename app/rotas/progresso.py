from flask import Blueprint, abort, flash, jsonify, redirect, request, url_for
from flask.typing import ResponseReturnValue
from flask_login import current_user, login_required
from sqlalchemy import select

from ..extensoes import db
from ..formularios import FormStatus
from ..modelos import Problema, StatusProblema, StatusTopico, Topico
from ..servicos.progresso import trocar_status_problema, trocar_status_topico

bp = Blueprint("progresso", __name__)


@bp.app_context_processor
def opcoes_de_status() -> dict:
    return {"status_de_topico": StatusTopico.OPCOES, "status_de_problema": StatusProblema.OPCOES}


@bp.post("/topicos/<slug>/status")
@login_required
def status_topico(slug: str) -> ResponseReturnValue:
    topico = Topico.disponivel_ou_404(slug)
    novo = _status_escolhido(StatusTopico.OPCOES)
    trocar_status_topico(current_user, topico, novo)
    return _responder(novo, StatusTopico.OPCOES, url_for("principal.topico", slug=topico.slug))


@bp.post("/problemas/<int:id>/status")
@login_required
def status_problema(id: int) -> ResponseReturnValue:
    problema = db.first_or_404(select(Problema).filter_by(id=id, situacao=Problema.APROVADO))
    novo = _status_escolhido(StatusProblema.OPCOES)
    trocar_status_problema(current_user, problema, novo)
    destino = url_for("principal.topico", slug=problema.topico.slug, _anchor="praticar")
    return _responder(novo, StatusProblema.OPCOES, destino)


def _status_escolhido(opcoes: dict[str, str]) -> str:
    form = FormStatus(opcoes)
    if not form.validate_on_submit():
        abort(400)
    return form.status.data


# O componente pcuff-status envia por fetch e pede JSON; sem JavaScript, o form volta para a página.
def _responder(novo: str, opcoes: dict[str, str], destino: str) -> ResponseReturnValue:
    if request.accept_mimetypes.best == "application/json":
        return jsonify(status=novo, rotulo=opcoes[novo])
    flash(f"Status salvo: {opcoes[novo]}.", "success")
    return redirect(destino)
