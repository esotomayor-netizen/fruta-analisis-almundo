from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/productores", tags=["Productores"])


@router.get("/", response_model=List[schemas.ProductorOut])
def listar_productores(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    nombre: Optional[str] = Query(None, description="Filtrar por nombre (parcial)"),
    db: Session = Depends(get_db),
):
    """Lista todos los productores con filtro opcional por nombre."""
    q = db.query(models.Productor)
    if nombre:
        q = q.filter(models.Productor.nombre.ilike(f"%{nombre}%"))
    return q.offset(skip).limit(limit).all()


@router.post("/", response_model=schemas.ProductorOut, status_code=201)
def crear_productor(payload: schemas.ProductorCreate, db: Session = Depends(get_db)):
    """Crea un nuevo productor."""
    if payload.rut:
        existe = db.query(models.Productor).filter(models.Productor.rut == payload.rut).first()
        if existe:
            raise HTTPException(400, detail=f"Ya existe un productor con RUT {payload.rut}")
    productor = models.Productor(**payload.model_dump())
    db.add(productor)
    db.commit()
    db.refresh(productor)
    return productor


@router.get("/{productor_id}", response_model=schemas.ProductorDetalle)
def obtener_productor(productor_id: int, db: Session = Depends(get_db)):
    """Obtiene un productor con sus predios."""
    productor = db.query(models.Productor).filter(models.Productor.id == productor_id).first()
    if not productor:
        raise HTTPException(404, detail="Productor no encontrado")
    return productor


@router.put("/{productor_id}", response_model=schemas.ProductorOut)
def actualizar_productor(
    productor_id: int,
    payload: schemas.ProductorUpdate,
    db: Session = Depends(get_db),
):
    """Actualiza datos de un productor."""
    productor = db.query(models.Productor).filter(models.Productor.id == productor_id).first()
    if not productor:
        raise HTTPException(404, detail="Productor no encontrado")
    data = payload.model_dump(exclude_unset=True)
    if "rut" in data and data["rut"]:
        existe = (
            db.query(models.Productor)
            .filter(models.Productor.rut == data["rut"], models.Productor.id != productor_id)
            .first()
        )
        if existe:
            raise HTTPException(400, detail=f"Ya existe otro productor con RUT {data['rut']}")
    for key, value in data.items():
        setattr(productor, key, value)
    db.commit()
    db.refresh(productor)
    return productor


@router.delete("/{productor_id}", status_code=204)
def eliminar_productor(productor_id: int, db: Session = Depends(get_db)):
    """Elimina un productor y todos sus predios (cascade)."""
    productor = db.query(models.Productor).filter(models.Productor.id == productor_id).first()
    if not productor:
        raise HTTPException(404, detail="Productor no encontrado")
    db.delete(productor)
    db.commit()
