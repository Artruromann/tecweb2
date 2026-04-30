from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import User
from app.models.user_model import AuthResponse, UserCredentials
from app.security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


@router.post("/register", response_model=AuthResponse)
def register(credentials: UserCredentials, db: Session = Depends(get_db)):
    username = credentials.username.strip().lower()
    if not username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario no puede estar vacio",
        )

    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya existe",
        )

    user = User(
        username=username,
        email=username,
        password_hash=hash_password(credentials.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"token": create_token(user.id), "user": user}


@router.post("/login", response_model=AuthResponse)
def login(credentials: UserCredentials, db: Session = Depends(get_db)):
    username = credentials.username.strip().lower()
    if not username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario no puede estar vacio",
        )

    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contrasena incorrectos",
        )

    return {"token": create_token(user.id), "user": user}
