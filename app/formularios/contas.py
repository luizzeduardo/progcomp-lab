from wtforms import BooleanField, EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError

from ..modelos import Usuario
from .base import Formulario, aparar


class FormCadastro(Formulario):
    nome = StringField("Nome", filters=[aparar], validators=[DataRequired(), Length(max=60)])
    email = EmailField("E-mail", filters=[aparar], validators=[DataRequired(), Email(), Length(max=120)])
    senha = PasswordField(
        "Senha", validators=[DataRequired(), Length(min=8, max=128, message="Use uma senha de 8 a 128 caracteres.")]
    )
    confirmacao = PasswordField(
        "Repita a senha", validators=[DataRequired(), EqualTo("senha", message="As senhas não são iguais.")]
    )
    enviar = SubmitField("Criar conta")

    def validate_email(self, campo):
        if Usuario.por_email(campo.data):
            raise ValidationError("Já existe uma conta com esse e-mail.")


class FormEntrar(Formulario):
    email = EmailField("E-mail", filters=[aparar], validators=[DataRequired(), Email(), Length(max=120)])
    senha = PasswordField("Senha", validators=[DataRequired()])
    lembrar = BooleanField("Continuar conectado")
    enviar = SubmitField("Entrar")
