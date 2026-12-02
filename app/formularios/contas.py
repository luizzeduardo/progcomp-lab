from wtforms import BooleanField, EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from ..modelos import Usuario
from .base import Formulario, aparar


# Campos usados por mais de um form, com os limites do model Usuario.
def _campo_nome() -> StringField:
    return StringField("Nome", filters=[aparar], validators=[DataRequired(), Length(max=Usuario.NOME_MAXIMO)])


def _campo_email() -> EmailField:
    validadores = [DataRequired(), Email(), Length(max=Usuario.EMAIL_MAXIMO)]
    return EmailField("E-mail", filters=[aparar], validators=validadores)


def _campo_senha_nova(rotulo: str) -> PasswordField:
    tamanho = Length(min=Usuario.SENHA_MINIMA, max=Usuario.SENHA_MAXIMA, message=Usuario.REGRA_DA_SENHA)
    return PasswordField(rotulo, validators=[DataRequired(), tamanho])


def _campo_confirmacao(rotulo: str, campo: str) -> PasswordField:
    return PasswordField(rotulo, validators=[DataRequired(), EqualTo(campo, message="As senhas não são iguais.")])


class FormCadastro(Formulario):
    nome = _campo_nome()
    email = _campo_email()
    senha = _campo_senha_nova("Senha")
    confirmacao = _campo_confirmacao("Repita a senha", "senha")
    enviar = SubmitField("Criar conta")

    def validate_email(self, campo) -> None:
        if Usuario.por_email(campo.data):
            raise ValidationError("Já existe uma conta com esse e-mail.")


class FormEntrar(Formulario):
    email = _campo_email()
    senha = PasswordField("Senha", validators=[DataRequired()])
    lembrar = BooleanField("Continuar conectado")
    enviar = SubmitField("Entrar")


class FormNome(Formulario):
    nome = _campo_nome()
    enviar = SubmitField("Salvar")


class FormTrocarSenha(Formulario):
    senha_atual = PasswordField("Senha atual", validators=[DataRequired()])
    nova = _campo_senha_nova("Nova senha")
    confirmacao = _campo_confirmacao("Repita a nova senha", "nova")
    enviar = SubmitField("Trocar senha")

    def validate_nova(self, campo) -> None:
        if campo.data == self.senha_atual.data:
            raise ValidationError("Escolha uma senha diferente da atual.")


class FormApagarConta(Formulario):
    senha = PasswordField("Sua senha", validators=[DataRequired()])
    enviar = SubmitField("Apagar minha conta")
