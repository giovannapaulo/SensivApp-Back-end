
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario, Paciente, Profissional
from app.schemas.auth import (
    CadastroSchema,
    LoginSchema,
    LoginResposta,
    UsuarioResposta,
    FotoUsuarioSchema
)
from app.services.seguranca import (
    gerar_hash_senha,
    verificar_senha,
    criar_token,
    obter_usuario_logado
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/cadastro", response_model=UsuarioResposta)
def cadastrar(dados: CadastroSchema, db: Session = Depends(get_db)):

    existente = db.query(Usuario).filter(
        Usuario.email == dados.email
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Este e-mail já está cadastrado."
        )

    if dados.tipo_usuario == "profissional":
        if not dados.registro_profissional or not dados.especialidade:
            raise HTTPException(
                status_code=400,
                detail="Profissionais precisam informar registro e especialidade."
            )

        registro_existente = db.query(Profissional).filter(
            Profissional.registro_profissional == dados.registro_profissional
        ).first()

        if registro_existente:
            raise HTTPException(
                status_code=409,
                detail="Este registro profissional já está cadastrado."
            )

    usuario = Usuario(
        nome=dados.nome,
        email=dados.email,
        senha_hash=gerar_hash_senha(dados.senha),
        tipo_usuario=dados.tipo_usuario,
        ativo=True
    )

    try:
        db.add(usuario)
        db.flush()

        if dados.tipo_usuario == "paciente":
            paciente = Paciente(
                id_paciente=usuario.id_usuario,
                data_nascimento=dados.data_nascimento,
                preferencia_tema="claro"
            )
            db.add(paciente)

        else:
            profissional = Profissional(
                id_profissional=usuario.id_usuario,
                registro_profissional=dados.registro_profissional,
                especialidade=dados.especialidade,
                descricao=dados.descricao
            )
            db.add(profissional)

        db.commit()
        db.refresh(usuario)

        return usuario

    except Exception:
        db.rollback()

        logger.exception("ERRO AO REALIZAR CADASTRO DE USUARIO")

        raise HTTPException(
            status_code=500,
            detail="Não foi possível realizar o cadastro."
        )


@router.post("/login", response_model=LoginResposta)
def login(dados: LoginSchema, db: Session = Depends(get_db)):

    usuario = db.query(Usuario).filter(
        Usuario.email == dados.email
    ).first()

    if not usuario or not verificar_senha(
        dados.senha,
        usuario.senha_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="E-mail ou senha incorretos."
        )

    if not usuario.ativo:
        raise HTTPException(
            status_code=403,
            detail="Esta conta está desativada."
        )

    token = criar_token(usuario.id_usuario)

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": usuario
    }


@router.get("/me", response_model=UsuarioResposta)
def meu_perfil(
    usuario: Usuario = Depends(obter_usuario_logado)
):
    return usuario


@router.patch("/me/foto", response_model=UsuarioResposta)
def atualizar_foto(
    dados: FotoUsuarioSchema,
    usuario_logado: Usuario = Depends(obter_usuario_logado),
    db: Session = Depends(get_db)
):
    usuario = db.query(Usuario).filter(
        Usuario.id_usuario == usuario_logado.id_usuario
    ).first()

    if not usuario:
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado."
        )

    try:
        usuario.url_foto = dados.url_foto

        db.commit()
        db.refresh(usuario)

        return usuario

    except Exception:
        db.rollback()

        logger.exception("ERRO AO ATUALIZAR FOTO DO USUARIO")

        raise HTTPException(
            status_code=500,
            detail="Não foi possível atualizar a foto."
        )


