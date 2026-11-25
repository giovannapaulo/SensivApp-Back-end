
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class LembreteCriar(BaseModel):
    id_paciente: int
    titulo: str = Field(min_length=2)
    descricao: Optional[str] = None
    data_hora: datetime


class LembreteAtualizar(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=2)
    descricao: Optional[str] = None
    data_hora: Optional[datetime] = None
    pausado: Optional[bool] = None


class LembreteStatusAtualizar(BaseModel):
    concluido: Optional[bool] = None
    lido: Optional[bool] = None


class LembreteResposta(BaseModel):
    id_lembrete: int
    id_paciente: int
    id_profissional: Optional[int] = None
    titulo: str
    descricao: Optional[str] = None
    data_hora: datetime
    concluido: Optional[bool] = None
    pausado: Optional[bool] = None
    lido: Optional[bool] = None
    criado_em: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
