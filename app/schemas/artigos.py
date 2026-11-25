
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ArtigoCriar(BaseModel):
    titulo: str
    resumo: Optional[str] = None
    conteudo: str
    categoria: Optional[str] = None
    imagem_url: Optional[str] = None
    publicado: bool = True


class ArtigoAtualizar(BaseModel):
    titulo: Optional[str] = None
    resumo: Optional[str] = None
    conteudo: Optional[str] = None
    categoria: Optional[str] = None
    imagem_url: Optional[str] = None
    publicado: Optional[bool] = None


class ArtigoResposta(BaseModel):
    id_artigo: int
    titulo: str
    resumo: Optional[str] = None
    conteudo: str
    categoria: Optional[str] = None
    imagem_url: Optional[str] = None
    autor: Optional[str] = None
    publicado: Optional[bool] = None
    data_publicacao: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
