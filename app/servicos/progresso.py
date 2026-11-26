import logging
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import selectinload

from ..extensoes import db
from ..modelos import MudancaStatus, Problema, StatusProblema, StatusTopico, Topico
from ..tempo import hoje_em_brasilia, inicio_do_dia_utc
from .atividade import Avanco, montar_grafico, primeiro_dia

log = logging.getLogger(__name__)


def trocar_status_topico(usuario, topico: Topico, novo: str) -> bool:
    registro = db.session.get(StatusTopico, (usuario.id, topico.id)) or StatusTopico(
        usuario_id=usuario.id, topico_id=topico.id, status=StatusTopico.PADRAO
    )
    return _trocar(usuario, registro, novo, topico, None)


def trocar_status_problema(usuario, problema: Problema, novo: str) -> bool:
    registro = db.session.get(StatusProblema, (usuario.id, problema.id)) or StatusProblema(
        usuario_id=usuario.id, problema_id=problema.id, status=StatusProblema.PADRAO
    )
    return _trocar(usuario, registro, novo, problema.topico, problema)


def _trocar(usuario, registro, novo: str, topico: Topico, problema: Problema | None) -> bool:
    anterior = registro.status
    if novo == anterior:
        return False

    registro.status = novo
    db.session.add(registro)
    db.session.add(
        MudancaStatus(
            usuario_id=usuario.id,
            topico_id=topico.id,
            problema_id=problema.id if problema else None,
            de=anterior,
            para=novo,
        )
    )
    db.session.commit()

    alvo = f"problema={problema.id}" if problema else f"topico={topico.slug}"
    log.info("status: usuario=%s %s %s -> %s", usuario.id, alvo, anterior, novo)
    return True


def status_dos_topicos(usuario) -> dict[int, str]:
    consulta = select(StatusTopico.topico_id, StatusTopico.status).filter_by(usuario_id=usuario.id)
    return dict(db.session.execute(consulta).all())


def status_dos_problemas(usuario) -> dict[int, str]:
    consulta = select(StatusProblema.problema_id, StatusProblema.status).filter_by(usuario_id=usuario.id)
    return dict(db.session.execute(consulta).all())


@dataclass(frozen=True)
class Contagem:
    valor: str
    rotulo: str
    quantidade: int


def resumo(usuario) -> dict[str, list[Contagem]]:
    """Quantos tópicos e problemas a pessoa tem em cada status, na ordem das opções."""
    total_topicos = db.session.scalar(select(func.count()).select_from(Topico).filter_by(disponivel=True))
    total_problemas = db.session.scalar(
        select(func.count()).select_from(Problema).filter_by(situacao=Problema.APROVADO)
    )
    return {
        "topicos": _contar(status_dos_topicos(usuario).values(), StatusTopico, total_topicos),
        "problemas": _contar(status_dos_problemas(usuario).values(), StatusProblema, total_problemas),
    }


def _contar(valores, modelo, total: int) -> list[Contagem]:
    contagem = Counter(valores)
    contagem[modelo.PADRAO] += total - sum(contagem.values())
    return [Contagem(valor, rotulo, contagem[valor]) for valor, rotulo in modelo.OPCOES.items()]


def avancos_desde(usuario, desde_utc: datetime) -> list[Avanco]:
    """Problemas marcados como resolvidos e tópicos marcados como praticando ou concluído."""
    consulta = select(MudancaStatus.momento, MudancaStatus.problema_id, MudancaStatus.topico_id).where(
        MudancaStatus.usuario_id == usuario.id,
        MudancaStatus.momento >= desde_utc,
        or_(
            and_(MudancaStatus.problema_id.is_not(None), MudancaStatus.para.in_(StatusProblema.AVANCOS)),
            and_(MudancaStatus.problema_id.is_(None), MudancaStatus.para.in_(StatusTopico.AVANCOS)),
        ),
    )
    return [Avanco(*linha) for linha in db.session.execute(consulta)]


def painel(usuario) -> dict:
    """O que a seção Seu progresso, na página inicial, mostra."""
    hoje = hoje_em_brasilia()
    avancos = avancos_desde(usuario, inicio_do_dia_utc(primeiro_dia(hoje)))
    return {"grafico": montar_grafico(avancos, hoje), "resumo": resumo(usuario), "recentes": trocas_recentes(usuario)}


def trocas_recentes(usuario, limite: int = 5) -> list[MudancaStatus]:
    consulta = (
        select(MudancaStatus)
        .filter_by(usuario_id=usuario.id)
        .order_by(MudancaStatus.momento.desc(), MudancaStatus.id.desc())
        .limit(limite)
        .options(selectinload(MudancaStatus.topico), selectinload(MudancaStatus.problema))
    )
    return list(db.session.scalars(consulta))
