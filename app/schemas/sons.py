
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SomCriar(BaseModel):
    titulo: str = Field(min_length=2)
    descricao: Optional[str] = None
    categoria: Optional[str] = None
    imagem_url: Optional[str] = None
    audio_url: str
    duracao_segundos: Optional[int] = None
    publicado: bool = True


class SomAtualizar(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=2)
    descricao: Optional[str] = None
    categoria: Optional[str] = None
    imagem_url: Optional[str] = None
    audio_url: Optional[str] = None
    duracao_segundos: Optional[int] = None
    publicado: Optional[bool] = None


class SomResposta(BaseModel):
    id_som: int
    titulo: str
    descricao: Optional[str] = None
    categoria: Optional[str] = None
    imagem_url: Optional[str] = None
    audio_url: str
    duracao_segundos: Optional[int] = None
    publicado: Optional[bool] = None
    criado_em: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
