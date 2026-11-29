from wtforms import SelectField, StringField, SubmitField, URLField
from wtforms.validators import URL, DataRequired, Length, Optional, ValidationError

from ..modelos import Problema, Secao
from .base import Formulario, aparar


class FormSugestao(Formulario):
    topico = SelectField("Tópico", coerce=int)
    nome = StringField("Nome do problema", filters=[aparar], validators=[DataRequired(), Length(max=100)])
    url = URLField("Link", filters=[aparar], validators=[DataRequired(), URL(message="Link inválido."), Length(max=300)])
    observacao = StringField(
        "Observação (opcional)",
        filters=[aparar],
        validators=[Optional(), Length(max=200)],
        description="Uma dica curta, como \"Dijkstra com um estado a mais\". Use `crases` para código.",
    )
    enviar = SubmitField("Enviar sugestão")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.topico.choices = {
            secao.titulo: [(topico.id, topico.titulo) for topico in secao.topicos if topico.disponivel]
            for secao in Secao.todas()
        }

    # O validador URL do WTForms já recusa o que não é http:// ou https:// (como javascript:).
    def validate_url(self, campo):
        if not campo.errors and Problema.existe(self.topico.data, campo.data):
            raise ValidationError("Esse problema já está neste tópico.")
