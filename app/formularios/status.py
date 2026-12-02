from wtforms import SelectField, SubmitField

from .base import Formulario


class FormStatus(Formulario):
    status = SelectField("Status")
    enviar = SubmitField("Salvar")

    def __init__(self, opcoes: dict[str, str], *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.status.choices = list(opcoes.items())
