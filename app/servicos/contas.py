from sqlalchemy import delete, update

from ..extensoes import db
from ..modelos import MudancaStatus, Problema, StatusProblema, StatusTopico, TentativaLogin, Usuario


def apagar_conta(usuario: Usuario) -> None:
    """Apaga a conta e o progresso dela. Os problemas aprovados que ela sugeriu ficam no guia, sem autor."""
    for modelo in (StatusTopico, StatusProblema, MudancaStatus):
        db.session.execute(delete(modelo).where(modelo.usuario_id == usuario.id))
    sugestoes = Problema.autor_id == usuario.id
    db.session.execute(delete(Problema).where(sugestoes, Problema.situacao != Problema.APROVADO))
    db.session.execute(update(Problema).where(sugestoes).values(autor_id=None))
    db.session.execute(delete(TentativaLogin).where(TentativaLogin.email == usuario.email))
    db.session.delete(usuario)
    db.session.commit()
