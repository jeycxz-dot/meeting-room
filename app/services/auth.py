from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets

import jwt

from app.config import settings
from app.models.user import User

_HASH_ITERATIONS = 100_000
_HASH_NAME = "sha256"
_SALT_SIZE = 16


def _hash_password_with_salt(password: str, salt: bytes) -> str:
    derived_key = hashlib.pbkdf2_hmac(
        _HASH_NAME,
        password.encode("utf-8"),
        salt,
        _HASH_ITERATIONS,
    )
    return derived_key.hex()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        algorithm, iterations, salt_hex, password_hash = hashed_password.split("$", 3)
    except ValueError:
        return False

    if algorithm != f"pbkdf2_{_HASH_NAME}":
        return False

    try:
        salt = bytes.fromhex(salt_hex)
        expected_iterations = int(iterations)
    except ValueError:
        return False

    derived_hash = hashlib.pbkdf2_hmac(
        _HASH_NAME,
        plain_password.encode("utf-8"),
        salt,
        expected_iterations,
    ).hex()
    return hmac.compare_digest(derived_hash, password_hash)


def get_password_hash(password: str) -> str:
    salt = secrets.token_bytes(_SALT_SIZE)
    password_hash = _hash_password_with_salt(password, salt)
    return (
        f"pbkdf2_{_HASH_NAME}${_HASH_ITERATIONS}${salt.hex()}${password_hash}"
    )


def create_access_token(user: User) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode = {
        "sub": str(user.id),
        "role": user.role.value,
        "exp": expire,
    }

    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )

