
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Usuario


password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer()


def gerar_hash_senha(senha: str) -> str:
    return password_hash.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    return password_hash.verify(senha, senha_hash)


def criar_token(usuario_id: int) -> str:
    expiracao = datetime.now(timezone.utc) + timedelta(hours=24)

    dados = {
        "sub": str(usuario_id),
        "exp": expiracao
    }

    return jwt.encode(
        dados,
        settings.SECRET_KEY,
        algorithm="HS256"
    )


def obter_usuario_logado(
    credenciais: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    erro = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            credenciais.credentials,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )

        usuario_id = payload.get("sub")

        if usuario_id is None:
            raise erro

    except JWTError:
        raise erro

    usuario = db.query(Usuario).filter(
        Usuario.id_usuario == int(usuario_id),
        Usuario.ativo == True
    ).first()

    if usuario is None:
        raise erro

    return usuario
