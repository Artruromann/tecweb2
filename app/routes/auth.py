from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import User
from app.models.user_model import (
    AuthResponse,
    LoginCodeResponse,
    RegisterRequest,
    UserCredentials,
    VerifyCodeRequest,
)
from app.security import (
    create_login_code,
    create_token,
    hash_password,
    verify_login_code,
    verify_password,
)
from app.services.email_service import send_email

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


@router.post("/register", response_model=AuthResponse)
def register(credentials: RegisterRequest, db: Session = Depends(get_db)):
    username = credentials.username.strip().lower()
    email = credentials.email.strip().lower()
    if not username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario no puede estar vacio",
        )
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo no puede estar vacio",
        )

    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya existe",
        )

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(credentials.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"token": create_token(user.id), "user": user}


@router.post("/login", response_model=LoginCodeResponse)
async def login(credentials: UserCredentials, db: Session = Depends(get_db)):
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

    code = create_login_code(user.id)
    try:
        await send_email(user.email, f"Tu codigo de inicio de sesion es: {code}")
    except Exception:
        return {
            "message": "Codigo generado. SMTP no esta configurado, usa el codigo de desarrollo.",
            "requires_code": True,
            "dev_code": code,
        }

    return {
        "message": f"Codigo enviado a {user.email}",
        "requires_code": True,
        "dev_code": None,
    }


@router.post("/verify-code", response_model=AuthResponse)
def verify_code(data: VerifyCodeRequest, db: Session = Depends(get_db)):
    username = data.username.strip().lower()
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_login_code(user.id, data.code):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Codigo invalido o expirado",
        )

    return {"token": create_token(user.id), "user": user}
