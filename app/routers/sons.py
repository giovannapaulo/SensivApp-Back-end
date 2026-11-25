
import uuid
from pathlib import Path

from fastapi import (
    APIRouter, Depends, HTTPException, UploadFile, File
)
from sqlalchemy.orm import Session
from supabase import create_client

from app.config import settings
from app.database import get_db
from app.models import Usuario, Paciente, SomRelaxante, FavoritoSom
from app.schemas.sons import SomCriar, SomAtualizar, SomResposta
from app.services.seguranca import obter_usuario_logado


router = APIRouter(
    prefix="/sons",
    tags=["Sons relaxantes"]
)

BUCKET = "sensivapp-audios"


def exigir_administrador(usuario: Usuario):
    if usuario.tipo_usuario != "administrador":
        raise HTTPException(
            status_code=403,
            detail="Somente administradores podem gerenciar os sons."
        )


def obter_paciente(usuario: Usuario, db: Session):
    if usuario.tipo_usuario != "paciente":
        raise HTTPException(
            status_code=403,
            detail="Esta funcionalidade é exclusiva para pacientes."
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


def cliente_supabase():
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SERVICE_ROLE_KEY
    )


# Upload de áudio para o Supabase Storage
@router.post("/upload-audio")
def upload_audio(
    arquivo: UploadFile = File(...),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_administrador(usuario)

    if not arquivo.content_type or not arquivo.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=400,
            detail="Envie um arquivo de áudio válido."
        )

    extensao = Path(arquivo.filename or "").suffix.lower()

    if extensao not in [".mp3", ".wav", ".m4a", ".ogg", ".aac"]:
        raise HTTPException(
            status_code=400,
            detail="Formato não permitido. Use MP3, WAV, M4A, OGG ou AAC."
        )

    nome_arquivo = f"{uuid.uuid4()}{extensao}"

    try:
        supabase = cliente_supabase()

        supabase.storage.from_(BUCKET).upload(
            path=nome_arquivo,
            file=arquivo.file,
            file_options={
                "content-type": arquivo.content_type,
                "upsert": "false"
            }
        )

        url = supabase.storage.from_(BUCKET).get_public_url(nome_arquivo)

        return {
            "mensagem": "Áudio enviado com sucesso.",
            "audio_url": url
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Não foi possível enviar o áudio ao armazenamento."
        )

    finally:
        arquivo.file.close()


# Listar sons publicados
@router.get("/", response_model=list[SomResposta])
def listar_sons(db: Session = Depends(get_db)):
    return (
        db.query(SomRelaxante)
        .filter(SomRelaxante.publicado == True)
        .order_by(SomRelaxante.criado_em.desc())
        .all()
    )


# Listar favoritos - deixar antes da rota com ID
@router.get("/favoritos/meus", response_model=list[SomResposta])
def listar_favoritos(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    return (
        db.query(SomRelaxante)
        .join(
            FavoritoSom,
            FavoritoSom.id_som == SomRelaxante.id_som
        )
        .filter(
            FavoritoSom.id_paciente == paciente.id_paciente,
            SomRelaxante.publicado == True
        )
        .order_by(FavoritoSom.data_favorito.desc())
        .all()
    )


# Buscar um som específico
@router.get("/{id_som}", response_model=SomResposta)
def buscar_som(
    id_som: int,
    db: Session = Depends(get_db)
):
    som = db.query(SomRelaxante).filter(
        SomRelaxante.id_som == id_som,
        SomRelaxante.publicado == True
    ).first()

    if not som:
        raise HTTPException(
            status_code=404,
            detail="Som não encontrado."
        )

    return som


# Cadastrar som - administrador
@router.post("/", response_model=SomResposta)
def criar_som(
    dados: SomCriar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_administrador(usuario)

    som = SomRelaxante(
        titulo=dados.titulo,
        descricao=dados.descricao,
        categoria=dados.categoria,
        imagem_url=dados.imagem_url,
        audio_url=dados.audio_url,
        duracao_segundos=dados.duracao_segundos,
        publicado=dados.publicado
    )

    db.add(som)
    db.commit()
    db.refresh(som)

    return som


# Editar som - administrador
@router.put("/{id_som}", response_model=SomResposta)
def atualizar_som(
    id_som: int,
    dados: SomAtualizar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_administrador(usuario)

    som = db.query(SomRelaxante).filter(
        SomRelaxante.id_som == id_som
    ).first()

    if not som:
        raise HTTPException(
            status_code=404,
            detail="Som não encontrado."
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    for campo, valor in alteracoes.items():
        setattr(som, campo, valor)

    db.commit()
    db.refresh(som)

    return som


# Despublicar som - administrador
@router.delete("/{id_som}")
def excluir_som(
    id_som: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_administrador(usuario)

    som = db.query(SomRelaxante).filter(
        SomRelaxante.id_som == id_som
    ).first()

    if not som:
        raise HTTPException(
            status_code=404,
            detail="Som não encontrado."
        )

    som.publicado = False
    db.commit()

    return {
        "mensagem": "Som removido da lista de publicação."
    }


# Favoritar som - paciente
@router.post("/{id_som}/favorito")
def favoritar_som(
    id_som: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    som = db.query(SomRelaxante).filter(
        SomRelaxante.id_som == id_som,
        SomRelaxante.publicado == True
    ).first()

    if not som:
        raise HTTPException(
            status_code=404,
            detail="Som não encontrado."
        )

    favorito = db.query(FavoritoSom).filter(
        FavoritoSom.id_paciente == paciente.id_paciente,
        FavoritoSom.id_som == id_som
    ).first()

    if favorito:
        return {"mensagem": "Som já está nos favoritos."}

    favorito = FavoritoSom(
        id_paciente=paciente.id_paciente,
        id_som=id_som
    )

    db.add(favorito)
    db.commit()

    return {"mensagem": "Som adicionado aos favoritos."}


# Desfavoritar som - paciente
@router.delete("/{id_som}/favorito")
def desfavoritar_som(
    id_som: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    favorito = db.query(FavoritoSom).filter(
        FavoritoSom.id_paciente == paciente.id_paciente,
        FavoritoSom.id_som == id_som
    ).first()

    if not favorito:
        raise HTTPException(
            status_code=404,
            detail="Som não está nos favoritos."
        )

    db.delete(favorito)
    db.commit()

    return {"mensagem": "Som removido dos favoritos."}
