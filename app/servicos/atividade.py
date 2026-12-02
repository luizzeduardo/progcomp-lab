from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from math import ceil
from typing import NamedTuple

from ..tempo import para_brasilia

SEMANAS = 53
ESPACO_MINIMO_ENTRE_MESES = 3  # colunas entre o nome de um mês e o do seguinte
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
DIAS_DA_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]


class Avanco(NamedTuple):
    momento: datetime  # UTC
    problema_id: int | None  # None: o avanço foi no próprio tópico
    topico_id: int


@dataclass(frozen=True)
class Dia:
    data: date
    problemas: int  # problemas marcados como resolvidos
    topicos: int  # tópicos marcados como praticando ou concluído
    nivel: int  # 0 (nenhum avanço) a 4 (o dia com mais avanços)

    @property
    def total(self) -> int:
        return self.problemas + self.topicos

    @property
    def rotulo(self) -> str:
        return f"{DIAS_DA_SEMANA[self.data.weekday()]}, {self.data:%d/%m/%Y}"


@dataclass(frozen=True)
class Grafico:
    semanas: list[list[Dia | None]]  # colunas de domingo a sábado; None = depois de hoje
    meses: list[tuple[int, str]]  # (coluna em que o mês começa, nome do mês)
    problemas: int  # problemas diferentes resolvidos no período
    topicos: int  # tópicos diferentes marcados como praticando ou concluído no período
    dias_com_avancos: list[Dia]  # do mais recente para o mais antigo


def primeiro_dia(hoje: date) -> date:
    domingo = hoje - timedelta(days=(hoje.weekday() + 1) % 7)
    return domingo - timedelta(weeks=SEMANAS - 1)


def montar_grafico(avancos: list[Avanco], hoje: date) -> Grafico:
    # Num mesmo dia, cada problema (ou tópico) conta uma vez, mesmo que tenha sido marcado de novo.
    problemas, topicos = defaultdict(set), defaultdict(set)
    for avanco in avancos:
        dia = para_brasilia(avanco.momento).date()
        if avanco.problema_id is None:
            topicos[dia].add(avanco.topico_id)
        else:
            problemas[dia].add(avanco.problema_id)

    inicio = primeiro_dia(hoje)
    passados = [inicio + timedelta(days=i) for i in range((hoje - inicio).days + 1)]
    maximo = max((len(problemas[dia]) + len(topicos[dia]) for dia in passados), default=0)

    def montar_dia(dia: date) -> Dia | None:
        if dia > hoje:
            return None
        total = len(problemas[dia]) + len(topicos[dia])
        return Dia(dia, len(problemas[dia]), len(topicos[dia]), ceil(4 * total / maximo) if total else 0)

    dias = [inicio + timedelta(days=i) for i in range(SEMANAS * 7)]
    semanas = [[montar_dia(dia) for dia in dias[i : i + 7]] for i in range(0, len(dias), 7)]
    return Grafico(
        semanas=semanas,
        meses=_rotulos_dos_meses(semanas),
        problemas=len(set().union(*(problemas[dia] for dia in passados))),
        topicos=len(set().union(*(topicos[dia] for dia in passados))),
        dias_com_avancos=[dia for semana in reversed(semanas) for dia in reversed(semana) if dia and dia.total],
    )


def _rotulos_dos_meses(semanas: list[list[Dia | None]]) -> list[tuple[int, str]]:
    rotulos = []
    for coluna, semana in enumerate(semanas):
        mes = semana[0].data.month
        if coluna == 0 or mes != semanas[coluna - 1][0].data.month:
            rotulos.append((coluna, MESES[mes - 1]))
    # Como no GitHub: se o mês da primeira coluna mal aparece, o nome dele encostaria no do próximo.
    if len(rotulos) > 1 and rotulos[1][0] - rotulos[0][0] < ESPACO_MINIMO_ENTRE_MESES:
        rotulos.pop(0)
    return rotulos
