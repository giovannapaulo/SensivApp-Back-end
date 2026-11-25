
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario, Paciente, ContatoEmergencia
from app.schemas.contatos import (
    ContatoCriar,
    ContatoAtualizar,
    ContatoResposta
)
from app.services.seguranca import obter_usuario_logado


router = APIRouter(
    prefix="/contatos-emergencia",
    tags=["Contatos de emergência"]
)


def obter_paciente(usuario: Usuario, db: Session):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Somente pacientes podem gerenciar contatos de emergência."
        )

    paciente = db.query(Paciente).filter(
        Paciente.id_paciente == usuario.id_usuario
    ).first()

    if not paciente:
        raise HTTPException(
            status_code=404,
            detail="Perfil de paciente não encontrado."
        )

    return paciente


@router.post("/", response_model=ContatoResposta)
def criar_contato(
    dados: ContatoCriar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    if dados.principal:
        db.query(ContatoEmergencia).filter(
            ContatoEmergencia.id_paciente == paciente.id_paciente
        ).update({"principal": False})

    contato = ContatoEmergencia(
        id_paciente=paciente.id_paciente,
        nome=dados.nome,
        telefone=dados.telefone,
        parentesco=dados.parentesco,
        principal=dados.principal
    )

    db.add(contato)
    db.commit()
    db.refresh(contato)

    return contato


@router.get("/", response_model=list[ContatoResposta])
def listar_contatos(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    return (
        db.query(ContatoEmergencia)
        .filter(
            ContatoEmergencia.id_paciente == paciente.id_paciente
        )
        .order_by(
            ContatoEmergencia.principal.desc(),
            ContatoEmergencia.nome.asc()
        )
        .all()
    )


@router.get("/{id_contato}", response_model=ContatoResposta)
def buscar_contato(
    id_contato: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    contato = db.query(ContatoEmergencia).filter(
        ContatoEmergencia.id_contato == id_contato,
        ContatoEmergencia.id_paciente == paciente.id_paciente
    ).first()

    if not contato:
        raise HTTPException(
            status_code=404,
            detail="Contato não encontrado."
        )

    return contato


@router.put("/{id_contato}", response_model=ContatoResposta)
def atualizar_contato(
    id_contato: int,
    dados: ContatoAtualizar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    contato = db.query(ContatoEmergencia).filter(
        ContatoEmergencia.id_contato == id_contato,
        ContatoEmergencia.id_paciente == paciente.id_paciente
    ).first()

    if not contato:
        raise HTTPException(
            status_code=404,
            detail="Contato não encontrado."
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    if alteracoes.get("principal") is True:
        db.query(ContatoEmergencia).filter(
            ContatoEmergencia.id_paciente == paciente.id_paciente,
            ContatoEmergencia.id_contato != id_contato
        ).update({"principal": False})

    for campo, valor in alteracoes.items():
        setattr(contato, campo, valor)

    db.commit()
    db.refresh(contato)

    return contato


@router.delete("/{id_contato}")
def excluir_contato(
    id_contato: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    contato = db.query(ContatoEmergencia).filter(
        ContatoEmergencia.id_contato == id_contato,
        ContatoEmergencia.id_paciente == paciente.id_paciente
    ).first()

    if not contato:
        raise HTTPException(
            status_code=404,
            detail="Contato não encontrado."
        )

    db.delete(contato)
    db.commit()

    return {
        "mensagem": "Contato de emergência excluído com sucesso."
    }
