
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario, Paciente, RegistroSintoma
from app.schemas.sintomas import (
    SintomaCriar,
    SintomaAtualizar,
    SintomaResposta
)
from app.services.seguranca import obter_usuario_logado


router = APIRouter(prefix="/sintomas", tags=["Diário de sintomas"])


def verificar_paciente(usuario: Usuario, db: Session):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Somente pacientes podem acessar o diário."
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


def classificar_gravidade(nivel: int) -> str:
    if nivel <= 2:
        return "leve"
    elif nivel == 3:
        return "moderado"
    return "grave"


@router.post("/", response_model=SintomaResposta)
def criar_registro(
    dados: SintomaCriar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = verificar_paciente(usuario, db)

    registro = RegistroSintoma(
        id_paciente=paciente.id_paciente,
        data_hora=datetime.now(timezone.utc),
        nivel_sobrecarga=dados.nivel_sobrecarga,
        gravidade=classificar_gravidade(dados.nivel_sobrecarga),
        anotacoes_diario=dados.anotacoes_diario,
        origem_registro=dados.origem_registro
    )

    db.add(registro)
    db.commit()
    db.refresh(registro)

    return registro


@router.get("/", response_model=list[SintomaResposta])
def listar_registros(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = verificar_paciente(usuario, db)

    return (
        db.query(RegistroSintoma)
        .filter(RegistroSintoma.id_paciente == paciente.id_paciente)
        .order_by(RegistroSintoma.data_hora.desc())
        .all()
    )


@router.get("/{id_registro}", response_model=SintomaResposta)
def buscar_registro(
    id_registro: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = verificar_paciente(usuario, db)

    registro = db.query(RegistroSintoma).filter(
        RegistroSintoma.id_registro == id_registro,
        RegistroSintoma.id_paciente == paciente.id_paciente
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Registro não encontrado."
        )

    return registro


@router.put("/{id_registro}", response_model=SintomaResposta)
def atualizar_registro(
    id_registro: int,
    dados: SintomaAtualizar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = verificar_paciente(usuario, db)

    registro = db.query(RegistroSintoma).filter(
        RegistroSintoma.id_registro == id_registro,
        RegistroSintoma.id_paciente == paciente.id_paciente
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Registro não encontrado."
        )

    if dados.nivel_sobrecarga is not None:
        registro.nivel_sobrecarga = dados.nivel_sobrecarga
        registro.gravidade = classificar_gravidade(
            dados.nivel_sobrecarga
        )

    if dados.anotacoes_diario is not None:
        registro.anotacoes_diario = dados.anotacoes_diario

    db.commit()
    db.refresh(registro)

    return registro


@router.delete("/{id_registro}")
def excluir_registro(
    id_registro: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = verificar_paciente(usuario, db)

    registro = db.query(RegistroSintoma).filter(
        RegistroSintoma.id_registro == id_registro,
        RegistroSintoma.id_paciente == paciente.id_paciente
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Registro não encontrado."
        )

    db.delete(registro)
    db.commit()

    return {"mensagem": "Registro excluído com sucesso."}
