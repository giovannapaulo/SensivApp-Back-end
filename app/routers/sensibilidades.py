
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Tag, Paciente, PacienteSensibilidade
from app.services.seguranca import obter_usuario_logado
from app.schemas.sensibilidades import (
    SensibilidadeAdicionar,
    TagCriar,
    TagResposta
)


router = APIRouter(
    prefix="/sensibilidades",
    tags=["Sensibilidades"]
)


def obter_paciente(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Apenas pacientes podem gerenciar suas sensibilidades."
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


@router.get("/tags", response_model=list[TagResposta])
def listar_tags(db: Session = Depends(get_db)):
    return db.query(Tag).order_by(Tag.nome.asc()).all()


@router.get("/minhas", response_model=list[TagResposta])
def listar_minhas_sensibilidades(
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    return (
        db.query(Tag)
        .join(
            PacienteSensibilidade,
            PacienteSensibilidade.id_tag == Tag.id_tag
        )
        .filter(
            PacienteSensibilidade.id_paciente == paciente.id_paciente
        )
        .order_by(Tag.nome.asc())
        .all()
    )


@router.post("/")
def adicionar_sensibilidade(
    dados: SensibilidadeAdicionar,
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    tag = db.query(Tag).filter(
        Tag.id_tag == dados.id_tag
    ).first()

    if not tag:
        raise HTTPException(
            status_code=404,
            detail="Sensibilidade não encontrada."
        )

    existente = db.query(PacienteSensibilidade).filter(
        PacienteSensibilidade.id_paciente == paciente.id_paciente,
        PacienteSensibilidade.id_tag == dados.id_tag
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Esta sensibilidade já está cadastrada."
        )

    sensibilidade = PacienteSensibilidade(
        id_paciente=paciente.id_paciente,
        id_tag=dados.id_tag
    )

    db.add(sensibilidade)
    db.commit()

    return {
        "mensagem": "Sensibilidade adicionada com sucesso.",
        "sensibilidade": tag.nome
    }


@router.delete("/{id_tag}")
def remover_sensibilidade(
    id_tag: int,
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    sensibilidade = db.query(PacienteSensibilidade).filter(
        PacienteSensibilidade.id_paciente == paciente.id_paciente,
        PacienteSensibilidade.id_tag == id_tag
    ).first()

    if not sensibilidade:
        raise HTTPException(
            status_code=404,
            detail="Sensibilidade não encontrada no seu perfil."
        )

    db.delete(sensibilidade)
    db.commit()

    return {
        "mensagem": "Sensibilidade removida com sucesso."
    }


@router.post("/tags", response_model=TagResposta)
def criar_tag(
    dados: TagCriar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "administrador":
        raise HTTPException(
            status_code=403,
            detail="Apenas administradores podem cadastrar sensibilidades."
        )

    nome = dados.nome.strip()

    existente = db.query(Tag).filter(
        Tag.nome.ilike(nome)
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Esta sensibilidade já está cadastrada."
        )

    tag = Tag(
        nome=nome,
        descricao=dados.descricao
    )

    db.add(tag)
    db.commit()
    db.refresh(tag)

    return tag
