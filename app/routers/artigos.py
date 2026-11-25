
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Usuario,
    Artigo,
    Paciente,
    FavoritoArtigo
)
from app.schemas.artigos import (
    ArtigoCriar,
    ArtigoAtualizar,
    ArtigoResposta
)
from app.services.seguranca import obter_usuario_logado


router = APIRouter(prefix="/artigos", tags=["Artigos"])


def exigir_profissional(usuario: Usuario):
    if usuario.tipo_usuario not in ["profissional", "administrador"]:
        raise HTTPException(
            status_code=403,
            detail="Somente profissionais podem realizar esta ação."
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


@router.get("/", response_model=list[ArtigoResposta])
def listar_artigos(db: Session = Depends(get_db)):
    return (
        db.query(Artigo)
        .filter(Artigo.publicado == True)
        .order_by(Artigo.data_publicacao.desc())
        .all()
    )


@router.get("/{id_artigo}", response_model=ArtigoResposta)
def buscar_artigo(
    id_artigo: int,
    db: Session = Depends(get_db)
):
    artigo = db.query(Artigo).filter(
        Artigo.id_artigo == id_artigo,
        Artigo.publicado == True
    ).first()

    if not artigo:
        raise HTTPException(
            status_code=404,
            detail="Artigo não encontrado."
        )

    return artigo


@router.post("/", response_model=ArtigoResposta)
def criar_artigo(
    dados: ArtigoCriar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_profissional(usuario)

    artigo = Artigo(
        titulo=dados.titulo,
        resumo=dados.resumo,
        conteudo=dados.conteudo,
        categoria=dados.categoria,
        imagem_url=dados.imagem_url,
        autor=usuario.nome,
        publicado=dados.publicado,
        data_publicacao=datetime.now(timezone.utc)
    )

    db.add(artigo)
    db.commit()
    db.refresh(artigo)

    return artigo


@router.put("/{id_artigo}", response_model=ArtigoResposta)
def atualizar_artigo(
    id_artigo: int,
    dados: ArtigoAtualizar,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_profissional(usuario)

    artigo = db.query(Artigo).filter(
        Artigo.id_artigo == id_artigo
    ).first()

    if not artigo:
        raise HTTPException(
            status_code=404,
            detail="Artigo não encontrado."
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    for campo, valor in alteracoes.items():
        setattr(artigo, campo, valor)

    db.commit()
    db.refresh(artigo)

    return artigo


@router.delete("/{id_artigo}")
def excluir_artigo(
    id_artigo: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    exigir_profissional(usuario)

    artigo = db.query(Artigo).filter(
        Artigo.id_artigo == id_artigo
    ).first()

    if not artigo:
        raise HTTPException(
            status_code=404,
            detail="Artigo não encontrado."
        )

    db.delete(artigo)
    db.commit()

    return {"mensagem": "Artigo excluído com sucesso."}


@router.post("/{id_artigo}/favorito")
def favoritar_artigo(
    id_artigo: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    artigo = db.query(Artigo).filter(
        Artigo.id_artigo == id_artigo,
        Artigo.publicado == True
    ).first()

    if not artigo:
        raise HTTPException(
            status_code=404,
            detail="Artigo não encontrado."
        )

    favorito = db.query(FavoritoArtigo).filter(
        FavoritoArtigo.id_paciente == paciente.id_paciente,
        FavoritoArtigo.id_artigo == id_artigo
    ).first()

    if favorito:
        return {"mensagem": "Artigo já está nos favoritos."}

    favorito = FavoritoArtigo(
        id_paciente=paciente.id_paciente,
        id_artigo=id_artigo,
        data_favorito=datetime.now(timezone.utc)
    )

    db.add(favorito)
    db.commit()

    return {"mensagem": "Artigo adicionado aos favoritos."}


@router.delete("/{id_artigo}/favorito")
def desfavoritar_artigo(
    id_artigo: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    favorito = db.query(FavoritoArtigo).filter(
        FavoritoArtigo.id_paciente == paciente.id_paciente,
        FavoritoArtigo.id_artigo == id_artigo
    ).first()

    if not favorito:
        raise HTTPException(
            status_code=404,
            detail="Artigo não está nos favoritos."
        )

    db.delete(favorito)
    db.commit()

    return {"mensagem": "Artigo removido dos favoritos."}


@router.get("/favoritos/meus", response_model=list[ArtigoResposta])
def listar_favoritos(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(obter_usuario_logado)
):
    paciente = obter_paciente(usuario, db)

    return (
        db.query(Artigo)
        .join(
            FavoritoArtigo,
            FavoritoArtigo.id_artigo == Artigo.id_artigo
        )
        .filter(
            FavoritoArtigo.id_paciente == paciente.id_paciente
        )
        .order_by(FavoritoArtigo.data_favorito.desc())
        .all()
    )
