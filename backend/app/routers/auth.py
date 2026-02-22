from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

import duckdb

from app.core.database import get_db
from app.core.auth import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.models.schemas import UserCreate, UserLogin, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: duckdb.DuckDBPyConnection = Depends(get_db),
) -> dict:
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    user_id = int(payload["sub"])
    row = db.execute(
        "SELECT id, username FROM users WHERE id = ?", [user_id]
    ).fetchone()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    return {"id": row[0], "username": row[1]}


@router.post("/register", response_model=TokenResponse)
def register(data: UserCreate, db: duckdb.DuckDBPyConnection = Depends(get_db)):
    existing = db.execute(
        "SELECT id FROM users WHERE username = ?", [data.username]
    ).fetchone()
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")

    hashed = hash_password(data.password)
    db.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        [data.username, hashed],
    )
    row = db.execute(
        "SELECT id, username FROM users WHERE username = ?", [data.username]
    ).fetchone()

    token = create_access_token(row[0], row[1])
    return TokenResponse(access_token=token, user_id=row[0], username=row[1])


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: duckdb.DuckDBPyConnection = Depends(get_db)):
    row = db.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        [data.username],
    ).fetchone()
    if not row or not verify_password(data.password, row[2]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(row[0], row[1])
    return TokenResponse(access_token=token, user_id=row[0], username=row[1])
