from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/predios", tags=["Predios"])


@router.get("/", response_model=List[schemas.PredioOut])
def listar_predios(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    productor_id: Optional[int] = Query(None, description="Filtrar por productor"),
    especie: Optional[str] = Query(None, description="Filtrar por especie de fruta"),
    db: Session = Depends(get_db),
):
    """Lista todos los predios con filtros opcionales."""
    q = db.query(models.Predio)
    if productor_id:
        q = q.filter(models.Predio.productor_id == productor_id)
    if especie:
        q = q.filter(models.Predio.especie.ilike(f"%{especie}%"))
    return q.offset(skip).limit(limit).all()


@router.post("/", response_model=schemas.PredioOut, status_code=201)
def crear_predio(payload: schemas.PredioCreate, db: Session = Depends(get_db)):
    """Crea un nuevo predio asociado a un productor."""
    productor = db.query(models.Productor).filter(models.Productor.id == payload.productor_id).first()
    if not productor:
        raise HTTPException(404, detail="Productor no encontrado")
    predio = models.Predio(**payload.model_dump())
    db.add(predio)
    db.commit()
    db.refresh(predio)
    return predio


@router.get("/{predio_id}", response_model=schemas.PredioDetalle)
def obtener_predio(predio_id: int, db: Session = Depends(get_db)):
    """Obtiene un predio con labores, aplicaciones y recomendaciones."""
    predio = db.query(models.Predio).filter(models.Predio.id == predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")
    return predio


@router.put("/{predio_id}", response_model=schemas.PredioOut)
def actualizar_predio(
    predio_id: int,
    payload: schemas.PredioUpdate,
    db: Session = Depends(get_db),
):
    """Actualiza datos de un predio."""
    predio = db.query(models.Predio).filter(models.Predio.id == predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")
    data = payload.model_dump(exclude_unset=True)
    if "productor_id" in data:
        productor = db.query(models.Productor).filter(models.Productor.id == data["productor_id"]).first()
        if not productor:
            raise HTTPException(404, detail="Productor no encontrado")
    for key, value in data.items():
        setattr(predio, key, value)
    db.commit()
    db.refresh(predio)
    return predio


@router.delete("/{predio_id}", status_code=204)
def eliminar_predio(predio_id: int, db: Session = Depends(get_db)):
    """Elimina un predio y todos sus registros asociados."""
    predio = db.query(models.Predio).filter(models.Predio.id == predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")
    db.delete(predio)
    db.commit()
