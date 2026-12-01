from datetime import date, datetime

from app.servicos.atividade import SEMANAS, Avanco, montar_grafico, primeiro_dia

HOJE = date(2026, 12, 2)  # uma quarta-feira


def resolvido(momento, problema=1, topico=1):
    return Avanco(momento, problema, topico)


def praticando(momento, topico=1):
    return Avanco(momento, None, topico)


def test_53_semanas_de_domingo_a_sabado_terminando_hoje():
    grafico = montar_grafico([], HOJE)
    assert len(grafico.semanas) == SEMANAS and all(len(semana) == 7 for semana in grafico.semanas)
    assert grafico.semanas[0][0].data == primeiro_dia(HOJE) and primeiro_dia(HOJE).weekday() == 6
    ultima = grafico.semanas[-1]
    assert ultima[3].data == HOJE and ultima[4:] == [None, None, None]


def test_avanco_conta_no_dia_de_brasilia():
    # 02:30 de 2/12 em UTC ainda é 23:30 de 1/12 em Brasília.
    grafico = montar_grafico([resolvido(datetime(2026, 12, 2, 2, 30))], HOJE)
    assert [(dia.data, dia.problemas, dia.topicos) for dia in grafico.dias_com_avancos] == [(date(2026, 12, 1), 1, 0)]
    assert grafico.dias_com_avancos[0].rotulo == "ter, 01/12/2026"


def test_no_mesmo_dia_cada_problema_e_cada_topico_contam_uma_vez():
    dia = datetime(2026, 11, 20, 15)
    avancos = [resolvido(dia, 1), resolvido(dia, 1), resolvido(dia, 2), praticando(dia, 5), praticando(dia, 5)]
    [unico] = montar_grafico(avancos, HOJE).dias_com_avancos
    assert (unico.problemas, unico.topicos, unico.total) == (2, 1, 3)


def test_niveis_proporcionais_ao_dia_com_mais_avancos():
    avancos = [
        resolvido(datetime(2026, 11, 10, 15), 1),
        resolvido(datetime(2026, 11, 11, 15), 1),
        resolvido(datetime(2026, 11, 11, 15), 2),
        *[resolvido(datetime(2026, 11, 12, 15), p) for p in (1, 2)],
        *[praticando(datetime(2026, 11, 12, 15), t) for t in (1, 2)],
    ]
    grafico = montar_grafico(avancos, HOJE)
    assert {dia.data.day: dia.nivel for dia in grafico.dias_com_avancos} == {10: 1, 11: 2, 12: 4}
    assert [dia.data.day for dia in grafico.dias_com_avancos] == [12, 11, 10]
    # No resumo do período, cada problema e cada tópico contam uma vez só.
    assert (grafico.problemas, grafico.topicos) == (2, 2)


def test_avancos_de_antes_do_grafico_ficam_de_fora():
    grafico = montar_grafico([resolvido(datetime(2025, 1, 1, 15))], HOJE)
    assert (grafico.problemas, grafico.topicos, grafico.dias_com_avancos) == (0, 0, [])


def test_meses_comecam_na_coluna_certa():
    grafico = montar_grafico([], HOJE)
    meses = {nome: coluna for coluna, nome in grafico.meses}
    assert grafico.semanas[meses["dez"]][0].data.month == 12 and grafico.semanas[meses["dez"] - 1][0].data.month == 11
    assert len(meses) == 12
