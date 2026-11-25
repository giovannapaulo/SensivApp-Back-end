
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DicaInformativa
from app.services.seguranca import obter_usuario_logado
from app.schemas.dicas import (
    DicaCriar,
    DicaAtualizar,
    DicaResposta
)


router = APIRouter(
    prefix="/dicas",
    tags=["Dicas informativas"]
)


def exigir_administrador(usuario):
    if usuario.tipo_usuario != "administrador":
        raise HTTPException(
            status_code=403,
            detail="Apenas administradores podem gerenciar dicas."
        )


# Lista as dicas ativas para o aplicativo
@router.get("/", response_model=list[DicaResposta])
def listar_dicas(db: Session = Depends(get_db)):
    return db.query(DicaInformativa).filter(
        DicaInformativa.ativo == True
    ).order_by(
        DicaInformativa.ordem.asc(),
        DicaInformativa.id_dica.asc()
    ).all()


# Consulta uma dica específica
@router.get("/{id_dica}", response_model=DicaResposta)
def buscar_dica(
    id_dica: int,
    db: Session = Depends(get_db)
):
    dica = db.query(DicaInformativa).filter(
        DicaInformativa.id_dica == id_dica,
        DicaInformativa.ativo == True
    ).first()

    if not dica:
        raise HTTPException(
            status_code=404,
            detail="Dica não encontrada."
        )

    return dica


# Cadastra uma dica
@router.post("/", response_model=DicaResposta)
def criar_dica(
    dados: DicaCriar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_administrador(usuario)

    dica = DicaInformativa(**dados.model_dump())

    db.add(dica)
    db.commit()
    db.refresh(dica)

    return dica


# Atualiza uma dica
@router.put("/{id_dica}", response_model=DicaResposta)
def atualizar_dica(
    id_dica: int,
    dados: DicaAtualizar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_administrador(usuario)

    dica = db.query(DicaInformativa).filter(
        DicaInformativa.id_dica == id_dica
    ).first()

    if not dica:
        raise HTTPException(
            status_code=404,
            detail="Dica não encontrada."
        )

    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(dica, campo, valor)

    db.commit()
    db.refresh(dica)

    return dica


# Desativa uma dica sem apagar seu registro
@router.delete("/{id_dica}")
def excluir_dica(
    id_dica: int,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    exigir_administrador(usuario)

    dica = db.query(DicaInformativa).filter(
        DicaInformativa.id_dica == id_dica
    ).first()

    if not dica:
        raise HTTPException(
            status_code=404,
            detail="Dica não encontrada."
        )

    dica.ativo = False

    db.commit()

    return {
        "mensagem": "Dica desativada com sucesso."
    }
