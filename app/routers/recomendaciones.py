from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/recomendaciones", tags=["Recomendaciones Fitosanitarias"])


@router.get("/", response_model=List[schemas.RecomendacionOut])
def listar_recomendaciones(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    predio_id: Optional[int] = Query(None, description="Filtrar por predio (None = recomendaciones globales)"),
    producto_id: Optional[int] = Query(None, description="Filtrar por producto"),
    solo_globales: bool = Query(False, description="Solo recomendaciones para todos los predios"),
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Lista recomendaciones fitosanitarias.

    - Las recomendaciones sin `predio_id` son **globales** (aplican a todos los productores).
    - Las recomendaciones con `predio_id` son **específicas** para ese predio.
    """
    q = db.query(models.Recomendacion)
    if solo_globales:
        q = q.filter(models.Recomendacion.predio_id.is_(None))
    elif predio_id is not None:
        q = q.filter(models.Recomendacion.predio_id == predio_id)
    if producto_id:
        q = q.filter(models.Recomendacion.producto_id == producto_id)
    if fecha_desde:
        q = q.filter(models.Recomendacion.fecha_emision >= fecha_desde)
    if fecha_hasta:
        q = q.filter(models.Recomendacion.fecha_emision <= fecha_hasta)
    return q.order_by(models.Recomendacion.fecha_emision.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=schemas.RecomendacionOut, status_code=201)
def crear_recomendacion(payload: schemas.RecomendacionCreate, db: Session = Depends(get_db)):
    """
    Emite una recomendación fitosanitaria.

    - Si `predio_id` es **null**, la recomendación aplica a **todos los predios/productores**.
    - Si se especifica `predio_id`, la recomendación es para ese predio en particular.
    """
    if payload.predio_id is not None:
        predio = db.query(models.Predio).filter(models.Predio.id == payload.predio_id).first()
        if not predio:
            raise HTTPException(404, detail="Predio no encontrado")

    producto = db.query(models.ProductoFitosanitario).filter(
        models.ProductoFitosanitario.id == payload.producto_id
    ).first()
    if not producto:
        raise HTTPException(404, detail="Producto fitosanitario no encontrado")

    recomendacion = models.Recomendacion(**payload.model_dump())
    db.add(recomendacion)
    db.commit()
    db.refresh(recomendacion)
    return recomendacion


@router.get("/{recomendacion_id}", response_model=schemas.RecomendacionOut)
def obtener_recomendacion(recomendacion_id: int, db: Session = Depends(get_db)):
    rec = db.query(models.Recomendacion).filter(models.Recomendacion.id == recomendacion_id).first()
    if not rec:
        raise HTTPException(404, detail="Recomendación no encontrada")
    return rec


@router.put("/{recomendacion_id}", response_model=schemas.RecomendacionOut)
def actualizar_recomendacion(
    recomendacion_id: int,
    payload: schemas.RecomendacionUpdate,
    db: Session = Depends(get_db),
):
    rec = db.query(models.Recomendacion).filter(models.Recomendacion.id == recomendacion_id).first()
    if not rec:
        raise HTTPException(404, detail="Recomendación no encontrada")
    data = payload.model_dump(exclude_unset=True)
    if "predio_id" in data and data["predio_id"] is not None:
        predio = db.query(models.Predio).filter(models.Predio.id == data["predio_id"]).first()
        if not predio:
            raise HTTPException(404, detail="Predio no encontrado")
    if "producto_id" in data:
        producto = db.query(models.ProductoFitosanitario).filter(
            models.ProductoFitosanitario.id == data["producto_id"]
        ).first()
        if not producto:
            raise HTTPException(404, detail="Producto fitosanitario no encontrado")
    for key, value in data.items():
        setattr(rec, key, value)
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/{recomendacion_id}", status_code=204)
def eliminar_recomendacion(recomendacion_id: int, db: Session = Depends(get_db)):
    rec = db.query(models.Recomendacion).filter(models.Recomendacion.id == recomendacion_id).first()
    if not rec:
        raise HTTPException(404, detail="Recomendación no encontrada")
    db.delete(rec)
    db.commit()


@router.get("/vigentes/para-predio/{predio_id}", response_model=List[schemas.RecomendacionOut])
def recomendaciones_vigentes_predio(
    predio_id: int,
    db: Session = Depends(get_db),
):
    """
    Devuelve todas las recomendaciones vigentes para un predio:
    incluye las **específicas del predio** más las **globales** (sin predio asignado).

    Ordenadas por fecha de aplicación sugerida.
    """
    predio = db.query(models.Predio).filter(models.Predio.id == predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")

    hoy = date.today()

    # Recomendaciones específicas del predio
    especificas = (
        db.query(models.Recomendacion)
        .filter(
            models.Recomendacion.predio_id == predio_id,
            (models.Recomendacion.fecha_aplicacion_sugerida >= hoy)
            | (models.Recomendacion.fecha_aplicacion_sugerida.is_(None)),
        )
        .all()
    )

    # Recomendaciones globales (para todos)
    globales = (
        db.query(models.Recomendacion)
        .filter(
            models.Recomendacion.predio_id.is_(None),
            (models.Recomendacion.fecha_aplicacion_sugerida >= hoy)
            | (models.Recomendacion.fecha_aplicacion_sugerida.is_(None)),
        )
        .all()
    )

    todas = especificas + globales
    todas.sort(key=lambda r: r.fecha_aplicacion_sugerida or date.max)
    return todas
