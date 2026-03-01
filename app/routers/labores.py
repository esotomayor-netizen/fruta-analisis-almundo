from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/labores", tags=["Labores Culturales"])


@router.get("/", response_model=List[schemas.LaborCulturalOut])
def listar_labores(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    predio_id: Optional[int] = Query(None, description="Filtrar por predio"),
    tipo_labor: Optional[models.TipoLabor] = Query(None, description="Filtrar por tipo de labor"),
    fecha_desde: Optional[date] = Query(None, description="Fecha inicio (YYYY-MM-DD)"),
    fecha_hasta: Optional[date] = Query(None, description="Fecha fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """
    Lista labores culturales con filtros opcionales.

    Tipos disponibles: `poda`, `raleo`, `riego`, `cosecha`, `fertilizacion`, `otro`
    """
    q = db.query(models.LaborCultural)
    if predio_id:
        q = q.filter(models.LaborCultural.predio_id == predio_id)
    if tipo_labor:
        q = q.filter(models.LaborCultural.tipo_labor == tipo_labor)
    if fecha_desde:
        q = q.filter(models.LaborCultural.fecha >= fecha_desde)
    if fecha_hasta:
        q = q.filter(models.LaborCultural.fecha <= fecha_hasta)
    return q.order_by(models.LaborCultural.fecha.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=schemas.LaborCulturalOut, status_code=201)
def registrar_labor(payload: schemas.LaborCulturalCreate, db: Session = Depends(get_db)):
    """Registra una nueva labor cultural en un predio."""
    predio = db.query(models.Predio).filter(models.Predio.id == payload.predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")
    labor = models.LaborCultural(**payload.model_dump())
    db.add(labor)
    db.commit()
    db.refresh(labor)
    return labor


@router.get("/{labor_id}", response_model=schemas.LaborCulturalOut)
def obtener_labor(labor_id: int, db: Session = Depends(get_db)):
    labor = db.query(models.LaborCultural).filter(models.LaborCultural.id == labor_id).first()
    if not labor:
        raise HTTPException(404, detail="Labor no encontrada")
    return labor


@router.put("/{labor_id}", response_model=schemas.LaborCulturalOut)
def actualizar_labor(
    labor_id: int,
    payload: schemas.LaborCulturalUpdate,
    db: Session = Depends(get_db),
):
    labor = db.query(models.LaborCultural).filter(models.LaborCultural.id == labor_id).first()
    if not labor:
        raise HTTPException(404, detail="Labor no encontrada")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(labor, key, value)
    db.commit()
    db.refresh(labor)
    return labor


@router.delete("/{labor_id}", status_code=204)
def eliminar_labor(labor_id: int, db: Session = Depends(get_db)):
    labor = db.query(models.LaborCultural).filter(models.LaborCultural.id == labor_id).first()
    if not labor:
        raise HTTPException(404, detail="Labor no encontrada")
    db.delete(labor)
    db.commit()


@router.get("/resumen/por-predio/{predio_id}")
def resumen_labores_predio(predio_id: int, db: Session = Depends(get_db)):
    """
    Resumen de labores por tipo para un predio específico.
    Útil para ver cuántas veces se realizó cada labor.
    """
    predio = db.query(models.Predio).filter(models.Predio.id == predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")

    labores = db.query(models.LaborCultural).filter(models.LaborCultural.predio_id == predio_id).all()

    resumen: dict = {}
    for labor in labores:
        tipo = labor.tipo_labor.value
        if tipo not in resumen:
            resumen[tipo] = {"cantidad": 0, "ultima_fecha": None, "superficie_total_ha": 0}
        resumen[tipo]["cantidad"] += 1
        if labor.superficie_trabajada_ha:
            resumen[tipo]["superficie_total_ha"] += labor.superficie_trabajada_ha
        if resumen[tipo]["ultima_fecha"] is None or labor.fecha > resumen[tipo]["ultima_fecha"]:
            resumen[tipo]["ultima_fecha"] = labor.fecha

    return {
        "predio_id": predio_id,
        "nombre_predio": predio.nombre,
        "total_labores": len(labores),
        "por_tipo": resumen,
    }
