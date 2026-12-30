from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import Token, UtilisateurCreate, UtilisateurRead
from app.modules.auth.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UtilisateurRead, status_code=201)
def register(data: UtilisateurCreate, db: Session = Depends(get_db)):
    if not data.consentement:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Consentement requis")
    existing = db.scalar(select(Utilisateur).where(Utilisateur.email == data.email))
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email déjà utilisé")
    user = Utilisateur(
        email=data.email,
        mot_de_passe_hash=hash_password(data.mot_de_passe),
        consentement=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(Utilisateur).where(Utilisateur.email == form.username))
    if not user or not verify_password(form.password, user.mot_de_passe_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Identifiants invalides")
    return Token(access_token=create_access_token(str(user.id), user.role))

@router.get("/me", response_model=UtilisateurRead)
def me(user: Utilisateur = Depends(get_current_user)):
    return user