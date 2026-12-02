from sqlalchemy import func, select

from app.extensoes import db
from app.modelos import Problema, Subtopico, Topico, Usuario


def _contar(app, modelo):
    with app.app_context():
        return db.session.scalar(select(func.count()).select_from(modelo))


def test_iniciar_banco_de_novo_nao_duplica_nem_apaga_sugestoes(app, criar_usuario):
    with app.app_context():
        topico = db.session.scalar(select(Topico).filter_by(slug="fft"))
        db.session.add(Problema(topico=topico, nome="Sugerido", url="https://atcoder.jp/x", situacao=Problema.PENDENTE))
        db.session.commit()

    resultado = app.test_cli_runner().invoke(args=["iniciar-banco"])
    assert "18 tópicos e 82 problemas da equipe" in resultado.output
    assert _contar(app, Topico) == 18
    assert _contar(app, Problema) == 83


def test_iniciar_banco_de_novo_atualiza_os_subtopicos(app):
    total = _contar(app, Subtopico)
    with app.app_context():
        topico = db.session.scalar(select(Topico).filter_by(slug="fft"))
        topico.subtopicos.append(Subtopico(ancora="antiga", titulo="Seção que saiu", ordem=99))
        db.session.commit()

    app.test_cli_runner().invoke(args=["iniciar-banco"])
    assert _contar(app, Subtopico) == total == 69
    with app.app_context():
        assert db.session.scalar(select(Subtopico).filter_by(ancora="antiga")) is None


def test_criar_admin_cria_e_depois_promove(app, criar_usuario):
    executar = app.test_cli_runner().invoke
    resultado = executar(args=["criar-admin", "--nome", "Luiz", "--email", "Luiz@Exemplo.com", "--senha", "segredo123"])
    assert resultado.exit_code == 0, resultado.output

    criar_usuario(nome="Caio", email="caio@exemplo.com")
    executar(args=["criar-admin", "--nome", "Caio", "--email", "caio@exemplo.com", "--senha", "outrasenha"])
    with app.app_context():
        admins = db.session.scalars(select(Usuario).filter_by(admin=True)).all()
        assert sorted(usuario.email for usuario in admins) == ["caio@exemplo.com", "luiz@exemplo.com"]


def test_criar_admin_recusa_senha_curta(app):
    resultado = app.test_cli_runner().invoke(args=["criar-admin", "--nome", "L", "--email", "l@x.com", "--senha", "curta"])
    assert resultado.exit_code != 0 and "Use uma senha de 8 a 128 caracteres." in resultado.output


def test_log_registra_requisicoes_e_eventos(app, cliente, criar_usuario, entrar):
    criar_usuario()
    entrar(senha="errada123")
    entrar()
    cliente.get("/problemas/sugerir")

    log = app.config["LOG_ARQUIVO"].read_text(encoding="utf-8")
    assert "WARNING app.rotas.contas: login falhou: email=ana@exemplo.com" in log
    assert "INFO app.rotas.contas: login: usuario=1" in log
    assert "GET /problemas/sugerir -> 200" in log
    assert "INFO app.comandos: Banco pronto" in log
