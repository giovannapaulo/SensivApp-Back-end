
from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, ConfigDict


class CadastroSchema(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    tipo_usuario: Literal["paciente", "profissional"] = "paciente"

    data_nascimento: Optional[date] = None
    registro_profissional: Optional[str] = None
    especialidade: Optional[str] = None
    descricao: Optional[str] = None


class LoginSchema(BaseModel):
    email: EmailStr
    senha: str


class UsuarioResposta(BaseModel):
    id_usuario: int
    nome: str
    email: str
    tipo_usuario: str
    url_foto: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class FotoUsuarioSchema(BaseModel):
    url_foto: Optional[str] = None


class LoginResposta(BaseModel):
    access_token: str
    token_type: str
    usuario: UsuarioResposta
