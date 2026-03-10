"""Router CRM: Actividades y seguimiento comercial."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActividadVenta
from app.schemas import ActividadVentaCreate, ActividadVentaUpdate, ActividadVentaOut

router = APIRouter(prefix="/crm/actividades", tags=["CRM - Actividades de Venta"])


@router.post("/", response_model=ActividadVentaOut, status_code=status.HTTP_201_CREATED)
def registrar_actividad(data: ActividadVentaCreate, db: Session = Depends(get_db)):
    """Registra una actividad comercial (llamada, reunión, email, visita, etc.)."""
    actividad = ActividadVenta(**data.model_dump())
    db.add(actividad)
    db.commit()
    db.refresh(actividad)
    return actividad


@router.get("/", response_model=List[ActividadVentaOut])
def listar_actividades(
    cliente_id: Optional[int] = Query(None),
    oportunidad_id: Optional[int] = Query(None),
    responsable: Optional[str] = Query(None),
    tipo_actividad: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Lista actividades de venta con filtros opcionales."""
    q = db.query(ActividadVenta)
    if cliente_id:
        q = q.filter(ActividadVenta.cliente_id == cliente_id)
    if oportunidad_id:
        q = q.filter(ActividadVenta.oportunidad_id == oportunidad_id)
    if responsable:
        q = q.filter(ActividadVenta.responsable.ilike(f"%{responsable}%"))
    if tipo_actividad:
        q = q.filter(ActividadVenta.tipo_actividad == tipo_actividad)
    return q.order_by(ActividadVenta.fecha.desc()).offset(skip).limit(limit).all()


@router.get("/proximos-pasos", response_model=List[ActividadVentaOut])
def proximos_pasos(
    responsable: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Devuelve las actividades que tienen un próximo paso pendiente
    (fecha_proximo_paso no nula), ordenadas por fecha más cercana.
    """
    from datetime import date
    q = (
        db.query(ActividadVenta)
        .filter(
            ActividadVenta.fecha_proximo_paso != None,
            ActividadVenta.fecha_proximo_paso >= date.today(),
        )
        .order_by(ActividadVenta.fecha_proximo_paso.asc())
    )
    if responsable:
        q = q.filter(ActividadVenta.responsable.ilike(f"%{responsable}%"))
    return q.all()


@router.get("/{actividad_id}", response_model=ActividadVentaOut)
def obtener_actividad(actividad_id: int, db: Session = Depends(get_db)):
    """Obtiene el detalle de una actividad."""
    actividad = db.query(ActividadVenta).filter(ActividadVenta.id == actividad_id).first()
    if not actividad:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    return actividad


@router.put("/{actividad_id}", response_model=ActividadVentaOut)
def actualizar_actividad(
    actividad_id: int, data: ActividadVentaUpdate, db: Session = Depends(get_db)
):
    """Actualiza una actividad de venta."""
    actividad = db.query(ActividadVenta).filter(ActividadVenta.id == actividad_id).first()
    if not actividad:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(actividad, field, value)
    db.commit()
    db.refresh(actividad)
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(actividad_id: int, db: Session = Depends(get_db)):
    """Elimina una actividad de venta."""
    actividad = db.query(ActividadVenta).filter(ActividadVenta.id == actividad_id).first()
    if not actividad:
        raise HTTPException(status_code=404, detail="Actividad no encontrada")
    db.delete(actividad)
    db.commit()
