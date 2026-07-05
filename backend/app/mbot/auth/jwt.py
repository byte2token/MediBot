import os
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-in-production-medibot-secret-key")
_ALGORITHM = "HS256"


def create_token(username, role):
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))
    )
    return jwt.encode(
        {"sub": username, "role": role, "exp": expire},
        _SECRET_KEY,
        algorithm=_ALGORITHM,
    )


def decode_token(token):
    try:
        return jwt.decode(token, _SECRET_KEY, algorithms=[_ALGORITHM])
    except JWTError:
        return None
