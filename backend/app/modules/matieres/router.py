import uuid

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.matieres.models import Matiere
from app.modules.matieres.schemas import MatiereCreate, MatiereRead, MatiereUpdate
from app.modules.utilisateurs.models import Utilisateur

router = APIRouter(prefix="/matieres", tags=["matieres"])


def get_owned_matiere(db: Session, matiere_id: uuid.UUID, user: Utilisateur) -> Matiere:
    matiere = db.get(Matiere, matiere_id)
    if matiere is None or matiere.utilisateur_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Matière introuvable")
    return matiere


@router.get("", response_model=list[MatiereRead])
def lister(db: Session = Depends(get_db), user: Utilisateur = Depends(get_current_user)):
    return db.scalars(select(Matiere).where(Matiere.utilisateur_id == user.id)).all()


@router.post("", response_model=MatiereRead, status_code=201)
def creer(
    data: MatiereCreate,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    matiere = Matiere(nom=data.nom, couleur=data.couleur, utilisateur_id=user.id)
    db.add(matiere)
    db.commit()
    db.refresh(matiere)
    return matiere


@router.get("/{matiere_id}", response_model=MatiereRead)
def lire(
    matiere_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    return get_owned_matiere(db, matiere_id, user)


@router.patch("/{matiere_id}", response_model=MatiereRead)
def modifier(
    matiere_id: uuid.UUID,
    data: MatiereUpdate,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    matiere = get_owned_matiere(db, matiere_id, user)
    for champ, valeur in data.model_dump(exclude_unset=True).items():
        setattr(matiere, champ, valeur)
    db.commit()
    db.refresh(matiere)
    return matiere


@router.delete("/{matiere_id}", status_code=204)
def supprimer(
    matiere_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: Utilisateur = Depends(get_current_user),
):
    matiere = get_owned_matiere(db, matiere_id, user)
    db.delete(matiere)
    db.commit()
    return Response(status_code=204)