
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    status
)
from sqlalchemy.orm import Session
from supabase import create_client

from app.database import get_db
from app.config import settings
from app.models import (
    Meditacao,
    FavoritoMeditacao,
    Paciente
)
from app.services.seguranca import obter_usuario_logado
from app.schemas.meditacoes import (
    MeditacaoCriar,
    MeditacaoAtualizar,
    MeditacaoResposta
)


router = APIRouter(
    prefix="/meditacoes",
    tags=["Meditações"]
)

BUCKET = "sensivapp-audios"


# Verifica se o usuário é administrador
def exigir_administrador(usuario=Depends(obter_usuario_logado)):
    if usuario.tipo_usuario != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Apenas administradores podem gerenciar meditações."
        )

    return usuario


# Verifica se o usuário é paciente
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


# Conecta ao Supabase Storage
def cliente_supabase():
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_SERVICE_ROLE_KEY
    )


# Upload de áudio para o Supabase Storage
@router.post("/upload-audio")
async def upload_audio(
    arquivo: UploadFile = File(...),
    usuario=Depends(exigir_administrador)
):
    extensao = Path(arquivo.filename).suffix.lower()

    extensoes_permitidas = [
        ".mp3",
        ".wav",
        ".m4a",
        ".ogg",
        ".aac"
    ]

    if extensao not in extensoes_permitidas:
        raise HTTPException(
            status_code=400,
            detail="Formato de áudio não permitido."
        )

    if arquivo.content_type and not arquivo.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=400,
            detail="O arquivo enviado precisa ser um áudio."
        )

    nome_arquivo = f"meditacoes/{uuid.uuid4()}{extensao}"

    try:
        conteudo = await arquivo.read()

        supabase = cliente_supabase()

        supabase.storage.from_(BUCKET).upload(
            path=nome_arquivo,
            file=conteudo,
            file_options={
                "content-type": arquivo.content_type or "audio/mpeg",
                "upsert": "false"
            }
        )

        url_publica = supabase.storage.from_(BUCKET).get_public_url(
            nome_arquivo
        )

        return {
            "mensagem": "Áudio enviado com sucesso!",
            "audio_url": url_publica,
            "nome_arquivo": nome_arquivo
        }

    except Exception as erro:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao enviar áudio: {str(erro)}"
        )

    finally:
        await arquivo.close()


# Lista todas as meditações publicadas
@router.get("/", response_model=list[MeditacaoResposta])
def listar_meditacoes(db: Session = Depends(get_db)):
    return db.query(Meditacao).filter(
        Meditacao.publicado == True
    ).order_by(
        Meditacao.criado_em.desc()
    ).all()


# Lista as meditações favoritas do paciente
# Esta rota precisa ficar antes de /{id_meditacao}
@router.get("/favoritos/meus", response_model=list[MeditacaoResposta])
def listar_favoritas(
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    favoritas = (
        db.query(Meditacao)
        .join(
            FavoritoMeditacao,
            FavoritoMeditacao.id_meditacao == Meditacao.id_meditacao
        )
        .filter(
            FavoritoMeditacao.id_paciente == paciente.id_paciente,
            Meditacao.publicado == True
        )
        .order_by(Meditacao.criado_em.desc())
        .all()
    )

    return favoritas


# Busca uma meditação específica
@router.get("/{id_meditacao}", response_model=MeditacaoResposta)
def buscar_meditacao(
    id_meditacao: int,
    db: Session = Depends(get_db)
):
    meditacao = db.query(Meditacao).filter(
        Meditacao.id_meditacao == id_meditacao,
        Meditacao.publicado == True
    ).first()

    if not meditacao:
        raise HTTPException(
            status_code=404,
            detail="Meditação não encontrada."
        )

    return meditacao


# Cadastra uma meditação
@router.post("/", response_model=MeditacaoResposta)
def criar_meditacao(
    dados: MeditacaoCriar,
    usuario=Depends(exigir_administrador),
    db: Session = Depends(get_db)
):
    meditacao = Meditacao(**dados.model_dump())

    db.add(meditacao)
    db.commit()
    db.refresh(meditacao)

    return meditacao


# Atualiza uma meditação
@router.put("/{id_meditacao}", response_model=MeditacaoResposta)
def atualizar_meditacao(
    id_meditacao: int,
    dados: MeditacaoAtualizar,
    usuario=Depends(exigir_administrador),
    db: Session = Depends(get_db)
):
    meditacao = db.query(Meditacao).filter(
        Meditacao.id_meditacao == id_meditacao
    ).first()

    if not meditacao:
        raise HTTPException(
            status_code=404,
            detail="Meditação não encontrada."
        )

    atualizacoes = dados.model_dump(exclude_unset=True)

    for campo, valor in atualizacoes.items():
        setattr(meditacao, campo, valor)

    db.commit()
    db.refresh(meditacao)

    return meditacao


# Despublica uma meditação (sem apagar definitivamente)
@router.delete("/{id_meditacao}")
def excluir_meditacao(
    id_meditacao: int,
    usuario=Depends(exigir_administrador),
    db: Session = Depends(get_db)
):
    meditacao = db.query(Meditacao).filter(
        Meditacao.id_meditacao == id_meditacao
    ).first()

    if not meditacao:
        raise HTTPException(
            status_code=404,
            detail="Meditação não encontrada."
        )

    meditacao.publicado = False

    db.commit()

    return {
        "mensagem": "Meditação despublicada com sucesso."
    }


# Adiciona uma meditação aos favoritos
@router.post("/{id_meditacao}/favorito")
def favoritar_meditacao(
    id_meditacao: int,
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    meditacao = db.query(Meditacao).filter(
        Meditacao.id_meditacao == id_meditacao,
        Meditacao.publicado == True
    ).first()

    if not meditacao:
        raise HTTPException(
            status_code=404,
            detail="Meditação não encontrada."
        )

    favorito_existente = db.query(FavoritoMeditacao).filter(
        FavoritoMeditacao.id_paciente == paciente.id_paciente,
        FavoritoMeditacao.id_meditacao == id_meditacao
    ).first()

    if favorito_existente:
        raise HTTPException(
            status_code=409,
            detail="Esta meditação já está nos seus favoritos."
        )

    favorito = FavoritoMeditacao(
        id_paciente=paciente.id_paciente,
        id_meditacao=id_meditacao
    )

    db.add(favorito)
    db.commit()

    return {
        "mensagem": "Meditação adicionada aos favoritos!"
    }


# Remove uma meditação dos favoritos
@router.delete("/{id_meditacao}/favorito")
def desfavoritar_meditacao(
    id_meditacao: int,
    paciente=Depends(obter_paciente),
    db: Session = Depends(get_db)
):
    favorito = db.query(FavoritoMeditacao).filter(
        FavoritoMeditacao.id_paciente == paciente.id_paciente,
        FavoritoMeditacao.id_meditacao == id_meditacao
    ).first()

    if not favorito:
        raise HTTPException(
            status_code=404,
            detail="Esta meditação não está nos seus favoritos."
        )

    db.delete(favorito)
    db.commit()

    return {
        "mensagem": "Meditação removida dos favoritos."
    }
