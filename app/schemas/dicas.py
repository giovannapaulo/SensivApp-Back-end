
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class DicaCriar(BaseModel):
    titulo: str = Field(min_length=2)
    descricao: str = Field(min_length=2)
    categoria: Optional[str] = None
    icone: Optional[str] = None
    cor: Optional[str] = None
    ordem: int = 0
    ativo: bool = True


class DicaAtualizar(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=2)
    descricao: Optional[str] = None
    categoria: Optional[str] = None
    icone: Optional[str] = None
    cor: Optional[str] = None
    ordem: Optional[int] = None
    ativo: Optional[bool] = None


class DicaResposta(BaseModel):
    id_dica: int
    titulo: str
    descricao: str
    categoria: Optional[str] = None
    icone: Optional[str] = None
    cor: Optional[str] = None
    ordem: Optional[int] = None
    ativo: Optional[bool] = None
    criado_em: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
