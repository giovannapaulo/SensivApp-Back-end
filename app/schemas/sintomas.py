
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SintomaCriar(BaseModel):
    nivel_sobrecarga: int = Field(ge=1, le=5)
    anotacoes_diario: Optional[str] = None
    origem_registro: str = "manual"


class SintomaAtualizar(BaseModel):
    nivel_sobrecarga: Optional[int] = Field(default=None, ge=1, le=5)
    anotacoes_diario: Optional[str] = None


class SintomaResposta(BaseModel):
    id_registro: int
    id_paciente: int
    data_hora: Optional[datetime] = None
    nivel_sobrecarga: int
    gravidade: Optional[str] = None
    anotacoes_diario: Optional[str] = None
    origem_registro: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
