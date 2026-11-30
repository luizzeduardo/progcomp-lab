import pytest

from app import create_app
from app.extensoes import db
from app.modelos import Usuario


@pytest.fixture
def app(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "teste",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "WTF_CSRF_ENABLED": False,
            "LOG_ARQUIVO": tmp_path / "teste.log",
            "LOG_NIVEL": "DEBUG",
        }
    )
    resultado = app.test_cli_runner().invoke(args=["iniciar-banco"])
    assert resultado.exit_code == 0, resultado.output
    return app


@pytest.fixture
def cliente(app):
    return app.test_client()


@pytest.fixture
def criar_usuario(app):
    def criar(nome="Ana", email="ana@exemplo.com", senha="segredo123", admin=False):
        with app.app_context():
            usuario = Usuario(nome=nome, email=email, admin=admin)
            usuario.definir_senha(senha)
            db.session.add(usuario)
            db.session.commit()
            return usuario.id

    return criar


@pytest.fixture
def entrar(cliente):
    def fazer_login(email="ana@exemplo.com", senha="segredo123"):
        return cliente.post("/entrar", data={"email": email, "senha": senha})

    return fazer_login
