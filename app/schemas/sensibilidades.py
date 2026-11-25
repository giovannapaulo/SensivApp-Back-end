
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SensibilidadeAdicionar(BaseModel):
    id_tag: int


class TagCriar(BaseModel):
    nome: str = Field(min_length=2)
    descricao: Optional[str] = None


class TagResposta(BaseModel):
    id_tag: int
    nome: str
    descricao: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
