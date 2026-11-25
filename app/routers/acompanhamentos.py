
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Acompanhamento, Paciente
from app.services.seguranca import obter_usuario_logado
from app.schemas.acompanhamentos import (
    AcompanhamentoCriar,
    AcompanhamentoAtualizar,
    AcompanhamentoResposta
)


router = APIRouter(
    prefix="/acompanhamentos",
    tags=["Acompanhamentos"]
)


# Lista os acompanhamentos do profissional logado
@router.get("/meus", response_model=list[AcompanhamentoResposta])
def listar_meus_acompanhamentos(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem acessar esta rota."
        )

    return db.query(Acompanhamento).filter(
        Acompanhamento.id_profissional == usuario.id_usuario
    ).order_by(
        Acompanhamento.criado_em.desc()
    ).all()


# Lista os profissionais que acompanham o paciente
@router.get("/paciente/meus", response_model=list[AcompanhamentoResposta])
def listar_acompanhamentos_paciente(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Apenas pacientes podem acessar esta rota."
        )

    return db.query(Acompanhamento).filter(
        Acompanhamento.id_paciente == usuario.id_usuario
    ).order_by(
        Acompanhamento.criado_em.desc()
    ).all()


# Cria um vínculo entre profissional e paciente
@router.post("/", response_model=AcompanhamentoResposta)
def criar_acompanhamento(
    dados: AcompanhamentoCriar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem criar acompanhamentos."
        )

    paciente = db.query(Paciente).filter(
        Paciente.id_paciente == dados.id_paciente
    ).first()

    if not paciente:
        raise HTTPException(
            status_code=404,
            detail="Paciente não encontrado."
        )

    vinculo_existente = db.query(Acompanhamento).filter(
        Acompanhamento.id_paciente == dados.id_paciente,
        Acompanhamento.id_profissional == usuario.id_usuario,
        Acompanhamento.status == "ativo"
    ).first()

    if vinculo_existente:
        raise HTTPException(
            status_code=409,
            detail="Este paciente já possui um acompanhamento ativo com você."
        )

    acompanhamento = Acompanhamento(
        id_paciente=dados.id_paciente,
        id_profissional=usuario.id_usuario,
        status="ativo"
    )

    db.add(acompanhamento)
    db.commit()
    db.refresh(acompanhamento)

    return acompanhamento


# Atualiza o status de um acompanhamento
@router.patch("/{id_vinculo}", response_model=AcompanhamentoResposta)
def atualizar_acompanhamento(
    id_vinculo: int,
    dados: AcompanhamentoAtualizar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem atualizar acompanhamentos."
        )

    status_permitidos = ["ativo", "encerrado", "pausado"]

    if dados.status not in status_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Status inválido. Utilize ativo, pausado ou encerrado."
        )

    acompanhamento = db.query(Acompanhamento).filter(
        Acompanhamento.id_vinculo == id_vinculo,
        Acompanhamento.id_profissional == usuario.id_usuario
    ).first()

    if not acompanhamento:
        raise HTTPException(
            status_code=404,
            detail="Acompanhamento não encontrado."
        )

    acompanhamento.status = dados.status

    db.commit()
    db.refresh(acompanhamento)

    return acompanhamento


# Consulta um acompanhamento específico
@router.get("/{id_vinculo}", response_model=AcompanhamentoResposta)
def buscar_acompanhamento(
    id_vinculo: int,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    consulta = db.query(Acompanhamento).filter(
        Acompanhamento.id_vinculo == id_vinculo
    )

    if usuario.tipo_usuario == "profissional":
        consulta = consulta.filter(
            Acompanhamento.id_profissional == usuario.id_usuario
        )
    elif usuario.tipo_usuario == "paciente":
        consulta = consulta.filter(
            Acompanhamento.id_paciente == usuario.id_usuario
        )
    else:
        raise HTTPException(
            status_code=403,
            detail="Acesso não permitido."
        )

    acompanhamento = consulta.first()

    if not acompanhamento:
        raise HTTPException(
            status_code=404,
            detail="Acompanhamento não encontrado."
        )

    return acompanhamento
