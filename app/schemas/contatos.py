
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ContatoCriar(BaseModel):
    nome: str = Field(min_length=2)
    telefone: str = Field(min_length=8)
    parentesco: Optional[str] = None
    principal: bool = False


class ContatoAtualizar(BaseModel):
    nome: Optional[str] = Field(default=None, min_length=2)
    telefone: Optional[str] = Field(default=None, min_length=8)
    parentesco: Optional[str] = None
    principal: Optional[bool] = None


class ContatoResposta(BaseModel):
    id_contato: int
    id_paciente: int
    nome: str
    telefone: str
    parentesco: Optional[str] = None
    principal: Optional[bool] = False

    model_config = ConfigDict(from_attributes=True)
