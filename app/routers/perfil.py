
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario, Paciente, Profissional
from app.services.seguranca import obter_usuario_logado
from app.schemas.perfil import PerfilAtualizar, PerfilResposta


router = APIRouter(
    prefix="/perfil",
    tags=["Perfil do usuário"]
)


@router.get("/me", response_model=PerfilResposta)
def meu_perfil(
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    paciente = None
    profissional = None

    if usuario.tipo_usuario == "paciente":
        paciente = db.query(Paciente).filter(
            Paciente.id_paciente == usuario.id_usuario
        ).first()

    elif usuario.tipo_usuario == "profissional":
        profissional = db.query(Profissional).filter(
            Profissional.id_profissional == usuario.id_usuario
        ).first()

    return {
        "usuario": usuario,
        "paciente": paciente,
        "profissional": profissional
    }


@router.put("/me", response_model=PerfilResposta)
def atualizar_meu_perfil(
    dados: PerfilAtualizar,
    usuario=Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    atualizacoes = dados.model_dump(exclude_unset=True)

    campos_usuario = ["nome", "email", "url_foto"]

    for campo in campos_usuario:
        if campo in atualizacoes:
            valor = atualizacoes[campo]

            if campo == "email":
                email_existente = db.query(Usuario).filter(
                    Usuario.email == valor,
                    Usuario.id_usuario != usuario.id_usuario
                ).first()

                if email_existente:
                    raise HTTPException(
                        status_code=409,
                        detail="Este e-mail já está sendo utilizado."
                    )

            setattr(usuario, campo, valor)

    if usuario.tipo_usuario == "paciente":
        paciente = db.query(Paciente).filter(
            Paciente.id_paciente == usuario.id_usuario
        ).first()

        if not paciente:
            raise HTTPException(
                status_code=404,
                detail="Perfil de paciente não encontrado."
            )

        campos_paciente = [
            "data_nascimento",
            "preferencia_tema"
        ]

        for campo in campos_paciente:
            if campo in atualizacoes:
                setattr(paciente, campo, atualizacoes[campo])

        if paciente.preferencia_tema not in ["claro", "escuro"]:
            raise HTTPException(
                status_code=400,
                detail="A preferência de tema deve ser claro ou escuro."
            )

    elif usuario.tipo_usuario == "profissional":
        profissional = db.query(Profissional).filter(
            Profissional.id_profissional == usuario.id_usuario
        ).first()

        if not profissional:
            raise HTTPException(
                status_code=404,
                detail="Perfil profissional não encontrado."
            )

        campos_profissional = [
            "registro_profissional",
            "especialidade",
            "descricao"
        ]

        for campo in campos_profissional:
            if campo in atualizacoes:
                setattr(profissional, campo, atualizacoes[campo])

    db.commit()
    db.refresh(usuario)

    paciente = db.query(Paciente).filter(
        Paciente.id_paciente == usuario.id_usuario
    ).first() if usuario.tipo_usuario == "paciente" else None

    profissional = db.query(Profissional).filter(
        Profissional.id_profissional == usuario.id_usuario
    ).first() if usuario.tipo_usuario == "profissional" else None

    return {
        "usuario": usuario,
        "paciente": paciente,
        "profissional": profissional
    }
