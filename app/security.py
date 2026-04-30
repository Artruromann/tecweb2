import hashlib
import hmac
import secrets
import time
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import User

security = HTTPBearer()
active_tokens: dict[str, int] = {}
login_codes: dict[int, tuple[str, float]] = {}


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000,
    ).hex()
    return f"{salt}:{password_hash}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_hash = stored_hash.split(":", 1)
    except ValueError:
        return False

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000,
    ).hex()
    return hmac.compare_digest(password_hash, expected_hash)


def create_token(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    active_tokens[token] = user_id
    return token


def create_login_code(user_id: int) -> str:
    code = f"{secrets.randbelow(1000000):06d}"
    expires_at = time.time() + 300
    login_codes[user_id] = (code, expires_at)
    return code


def verify_login_code(user_id: int, code: str) -> bool:
    stored_code = login_codes.get(user_id)
    if stored_code is None:
        return False

    expected_code, expires_at = stored_code
    if time.time() > expires_at:
        login_codes.pop(user_id, None)
        return False

    is_valid = hmac.compare_digest(expected_code, code.strip())
    if is_valid:
        login_codes.pop(user_id, None)
    return is_valid


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    user_id = active_tokens.get(credentials.credentials)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesion invalida o expirada",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado",
        )
    return user
