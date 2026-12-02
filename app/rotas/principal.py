from flask import Blueprint, render_template
from flask.typing import ResponseReturnValue
from flask_login import current_user

from ..modelos import Problema, Secao, StatusProblema, StatusTopico, Topico
from ..servicos.progresso import painel, status_dos_problemas, status_dos_topicos

bp = Blueprint("principal", __name__)


@bp.app_context_processor
def dados_do_menu() -> dict:
    return {"secoes_do_menu": Secao.todas()}


@bp.get("/")
def inicio() -> ResponseReturnValue:
    contexto = {"secoes": Secao.todas(com_subtopicos=True), "trilha": Topico.trilha(), "selos": {}}
    if current_user.is_authenticated:
        # Selo nos cards e na trilha só para quem já saiu do status padrão.
        contexto["selos"] = {
            topico_id: {"valor": status, "rotulo": StatusTopico.OPCOES[status]}
            for topico_id, status in status_dos_topicos(current_user).items()
            if status != StatusTopico.PADRAO
        }
        contexto.update(painel(current_user))
    return render_template("inicio.html", **contexto)


@bp.get("/topicos/<slug>")
def topico(slug: str) -> ResponseReturnValue:
    topico = Topico.disponivel_ou_404(slug)
    problemas = Problema.aprovados(topico)
    anterior, proximo = topico.vizinhos_na_trilha()
    logado = current_user.is_authenticated
    status = status_dos_problemas(current_user) if logado else {}
    return render_template(
        f"topicos/{topico.slug}.html",
        topico=topico,
        problemas=problemas,
        anterior=anterior,
        proximo=proximo,
        status_topico=(status_dos_topicos(current_user) if logado else {}).get(topico.id, StatusTopico.PADRAO),
        status_problemas={problema.id: status.get(problema.id, StatusProblema.PADRAO) for problema in problemas},
    )


# Easter egg: não aparece em nenhum menu nem link.
@bp.get("/baloes")
def baloes() -> ResponseReturnValue:
    return render_template("baloes.html")
