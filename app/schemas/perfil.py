
from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PerfilAtualizar(BaseModel):
    nome: Optional[str] = Field(default=None, min_length=2)
    email: Optional[EmailStr] = None
    url_foto: Optional[str] = None

    # Campos específicos do paciente
    data_nascimento: Optional[date] = None
    preferencia_tema: Optional[str] = None

    # Campos específicos do profissional
    registro_profissional: Optional[str] = None
    especialidade: Optional[str] = None
    descricao: Optional[str] = None


class UsuarioPerfilResposta(BaseModel):
    id_usuario: int
    nome: str
    email: str
    tipo_usuario: str
    url_foto: Optional[str] = None
    ativo: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)


class PacientePerfilResposta(BaseModel):
    id_paciente: int
    data_nascimento: Optional[date] = None
    preferencia_tema: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ProfissionalPerfilResposta(BaseModel):
    id_profissional: int
    registro_profissional: str
    especialidade: str
    descricao: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PerfilResposta(BaseModel):
    usuario: UsuarioPerfilResposta
    paciente: Optional[PacientePerfilResposta] = None
    profissional: Optional[ProfissionalPerfilResposta] = None
