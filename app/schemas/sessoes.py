
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SessaoCriar(BaseModel):
    id_vinculo: int
    data_sessao: datetime
    anotacoes_profissional: Optional[str] = None
    licao_de_casa: Optional[str] = None


class SessaoAtualizar(BaseModel):
    data_sessao: Optional[datetime] = None
    anotacoes_profissional: Optional[str] = None
    licao_de_casa: Optional[str] = None


class SessaoResposta(BaseModel):
    id_sessao: int
    id_vinculo: int
    data_sessao: datetime
    anotacoes_profissional: Optional[str] = None
    licao_de_casa: Optional[str] = None
    criado_em: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
