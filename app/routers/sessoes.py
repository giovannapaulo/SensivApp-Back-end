
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    SessaoDiarioProfissional,
    Acompanhamento
)
from app.services.seguranca import obter_usuario_logado
from app.schemas.sessoes import (
    SessaoCriar,
    SessaoAtualizar,
    SessaoResposta
)


router = APIRouter(
    prefix="/sessoes-diario",
    tags=["Sessões do diário profissional"]
)


def exigir_profissional(usuario):
    if usuario.tipo_usuario != "profissional":
        raise HTTPException(
            status_code=403,
            detail="Apenas profissionais podem realizar esta ação."
        )


def verificar_acompanhamento(
    id_vinculo: int,
    id_profissional: int,
    db: Session
):
    vinculo = db.query(Acompanhamento).filter(
        Acompanhamento.id_vinculo == id_vinculo,
        Acompanhamento.id_profissional == id_profissional,
        Acompanhamento.status == "ativo"
    ).first()

    if not vinculo:
        raise HTTPException(
            status_code=404,
            detail="Acompanhamento ativo não encontrado."
        )

    return vinculo


# Profissional registra uma sessão
@router.post("/", response_model=SessaoResposta)
def criar_sessao(
    dados: SessaoCriar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_profissional(usuario)

    verificar_acompanhamento(
        dados.id_vinculo,
        usuario.id_usuario,
        db
    )

    sessao = SessaoDiarioProfissional(
        id_vinculo=dados.id_vinculo,
        data_sessao=dados.data_sessao,
        anotacoes_profissional=dados.anotacoes_profissional,
        licao_de_casa=dados.licao_de_casa
    )

    db.add(sessao)
    db.commit()
    db.refresh(sessao)

    return sessao


# Lista as sessões dos pacientes acompanhados pelo profissional
@router.get("/profissional", response_model=list[SessaoResposta])
def listar_sessoes_profissional(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_profissional(usuario)

    return (
        db.query(SessaoDiarioProfissional)
        .join(
            Acompanhamento,
            Acompanhamento.id_vinculo ==
            SessaoDiarioProfissional.id_vinculo
        )
        .filter(
            Acompanhamento.id_profissional == usuario.id_usuario
        )
        .order_by(SessaoDiarioProfissional.data_sessao.desc())
        .all()
    )


# Paciente consulta as próprias sessões
@router.get("/paciente", response_model=list[SessaoResposta])
def listar_sessoes_paciente(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Apenas pacientes podem acessar esta rota."
        )

    return (
        db.query(SessaoDiarioProfissional)
        .join(
            Acompanhamento,
            Acompanhamento.id_vinculo ==
            SessaoDiarioProfissional.id_vinculo
        )
        .filter(
            Acompanhamento.id_paciente == usuario.id_usuario
        )
        .order_by(SessaoDiarioProfissional.data_sessao.desc())
        .all()
    )


# Consulta uma sessão específica
@router.get("/{id_sessao}", response_model=SessaoResposta)
def buscar_sessao(
    id_sessao: int,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    consulta = (
        db.query(SessaoDiarioProfissional)
        .join(
            Acompanhamento,
            Acompanhamento.id_vinculo ==
            SessaoDiarioProfissional.id_vinculo
        )
        .filter(
            SessaoDiarioProfissional.id_sessao == id_sessao
        )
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

    sessao = consulta.first()

    if not sessao:
        raise HTTPException(
            status_code=404,
            detail="Sessão não encontrada."
        )

    return sessao


# Profissional edita uma sessão própria
@router.put("/{id_sessao}", response_model=SessaoResposta)
def atualizar_sessao(
    id_sessao: int,
    dados: SessaoAtualizar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_profissional(usuario)

    sessao = (
        db.query(SessaoDiarioProfissional)
        .join(
            Acompanhamento,
            Acompanhamento.id_vinculo ==
            SessaoDiarioProfissional.id_vinculo
        )
        .filter(
            SessaoDiarioProfissional.id_sessao == id_sessao,
            Acompanhamento.id_profissional == usuario.id_usuario
        )
        .first()
    )

    if not sessao:
        raise HTTPException(
            status_code=404,
            detail="Sessão não encontrada."
        )

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(sessao, campo, valor)

    db.commit()
    db.refresh(sessao)

    return sessao


# Profissional exclui uma sessão própria
@router.delete("/{id_sessao}")
def excluir_sessao(
    id_sessao: int,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_profissional(usuario)

    sessao = (
        db.query(SessaoDiarioProfissional)
        .join(
            Acompanhamento,
            Acompanhamento.id_vinculo ==
            SessaoDiarioProfissional.id_vinculo
        )
        .filter(
            SessaoDiarioProfissional.id_sessao == id_sessao,
            Acompanhamento.id_profissional == usuario.id_usuario
        )
        .first()
    )

    if not sessao:
        raise HTTPException(
            status_code=404,
            detail="Sessão não encontrada."
        )

    db.delete(sessao)
    db.commit()

    return {"mensagem": "Sessão excluída com sucesso."}
