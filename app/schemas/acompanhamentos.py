
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AcompanhamentoCriar(BaseModel):
    id_paciente: int


class AcompanhamentoAtualizar(BaseModel):
    status: str


class AcompanhamentoResposta(BaseModel):
    id_vinculo: int
    id_paciente: int
    id_profissional: int
    data_inicio: Optional[date] = None
    status: Optional[str] = None
    criado_em: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
