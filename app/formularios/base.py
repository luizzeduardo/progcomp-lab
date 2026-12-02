import logging

from flask_wtf import FlaskForm

log = logging.getLogger(__name__)


def aparar(texto: str | None) -> str | None:
    return texto.strip() if isinstance(texto, str) else texto


class Formulario(FlaskForm):
    class Meta:
        locales = ["pt"]

    def validate_on_submit(self, extra_validators=None) -> bool:
        valido = super().validate_on_submit(extra_validators)
        if self.is_submitted() and not valido:
            log.debug("%s com erros: %s", type(self).__name__, self.errors)
        return valido
