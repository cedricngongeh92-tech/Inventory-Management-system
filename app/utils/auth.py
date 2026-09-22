"""Password hashing and authentication helper functions."""

import bcrypt


def hash_password(password: str) -> str:
    """Hash a plain-text password with bcrypt."""
    if not password:
        raise ValueError("Password cannot be empty.")

    password_bytes = password.encode("utf-8")
    hashed_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed_password.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Return True when a plain-text password matches a bcrypt hash."""
    if not password or not password_hash:
        return False

    return bcrypt.checkpw(
        password.encode("utf-8"),
        password_hash.encode("utf-8"),
    )
