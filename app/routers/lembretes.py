
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Lembrete, Paciente, Acompanhamento
from app.services.seguranca import obter_usuario_logado
from app.schemas.lembretes import (
    LembreteCriar,
    LembreteAtualizar,
    LembreteStatusAtualizar,
    LembreteResposta
)


router = APIRouter(
    prefix="/lembretes",
    tags=["Lembretes"]
)


def obter_paciente(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Apenas pacientes podem acessar esta funcionalidade."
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


def verificar_vinculo(
    id_paciente: int,
    id_profissional: int,
    db: Session
):
    vinculo = db.query(Acompanhamento).filter(
        Acompanhamento.id_paciente == id_paciente,
        Acompanhamento.id_profissional == id_profissional,
        Acompanhamento.status == "ativo"
    ).first()

    if not vinculo:
        raise HTTPException(
            status_code=403,
            detail="Não existe acompanhamento ativo com este paciente."
        )

    return vinculo


# Lista os lembretes do paciente logado
@router.get("/meus", response_model=list[LembreteResposta])
def listar_meus_lembretes(
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    return db.query(Lembrete).filter(
        Lembrete.id_paciente == paciente.id_paciente
    ).order_by(
        Lembrete.data_hora.asc()
    ).all()


# Lista os lembretes criados pelo profissional logado
@router.get("/profissional", response_model=list[LembreteResposta])
def listar_lembretes_profissional(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem acessar esta rota."
        )

    return db.query(Lembrete).filter(
        Lembrete.id_profissional == usuario.id_usuario
    ).order_by(
        Lembrete.data_hora.asc()
    ).all()


# Cria um lembrete para um paciente acompanhado
@router.post("/", response_model=LembreteResposta)
def criar_lembrete(
    dados: LembreteCriar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem criar lembretes."
        )

    paciente = db.query(Paciente).filter(
        Paciente.id_paciente == dados.id_paciente
    ).first()

    if not paciente:
        raise HTTPException(
            status_code=404,
            detail="Paciente não encontrado."
        )

    verificar_vinculo(
        dados.id_paciente,
        usuario.id_usuario,
        db
    )

    lembrete = Lembrete(
        id_paciente=dados.id_paciente,
        id_profissional=usuario.id_usuario,
        titulo=dados.titulo,
        descricao=dados.descricao,
        data_hora=dados.data_hora
    )

    db.add(lembrete)
    db.commit()
    db.refresh(lembrete)

    return lembrete


# Atualiza um lembrete criado pelo profissional
@router.put("/{id_lembrete}", response_model=LembreteResposta)
def atualizar_lembrete(
    id_lembrete: int,
    dados: LembreteAtualizar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem editar lembretes."
        )

    lembrete = db.query(Lembrete).filter(
        Lembrete.id_lembrete == id_lembrete,
        Lembrete.id_profissional == usuario.id_usuario
    ).first()

    if not lembrete:
        raise HTTPException(
            status_code=404,
            detail="Lembrete não encontrado."
        )

    atualizacoes = dados.model_dump(exclude_unset=True)

    for campo, valor in atualizacoes.items():
        setattr(lembrete, campo, valor)

    db.commit()
    db.refresh(lembrete)

    return lembrete


# Paciente marca lembrete como lido ou concluído
@router.patch("/{id_lembrete}/status", response_model=LembreteResposta)
def atualizar_status_lembrete(
    id_lembrete: int,
    dados: LembreteStatusAtualizar,
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    lembrete = db.query(Lembrete).filter(
        Lembrete.id_lembrete == id_lembrete,
        Lembrete.id_paciente == paciente.id_paciente
    ).first()

    if not lembrete:
        raise HTTPException(
            status_code=404,
            detail="Lembrete não encontrado."
        )

    atualizacoes = dados.model_dump(exclude_unset=True)

    for campo, valor in atualizacoes.items():
        setattr(lembrete, campo, valor)

    db.commit()
    db.refresh(lembrete)

    return lembrete


# Exclui um lembrete criado pelo profissional
@router.delete("/{id_lembrete}")
def excluir_lembrete(
    id_lembrete: int,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem excluir lembretes."
        )

    lembrete = db.query(Lembrete).filter(
        Lembrete.id_lembrete == id_lembrete,
        Lembrete.id_profissional == usuario.id_usuario
    ).first()

    if not lembrete:
        raise HTTPException(
            status_code=404,
            detail="Lembrete não encontrado."
        )

    db.delete(lembrete)
    db.commit()

    return {
        "mensagem": "Lembrete excluído com sucesso."
    }
