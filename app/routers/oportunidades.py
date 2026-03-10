"""Router CRM: Pipeline de oportunidades de venta."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import OportunidadVenta, EstadoOportunidad
from app.schemas import (
    OportunidadVentaCreate,
    OportunidadVentaUpdate,
    OportunidadVentaOut,
)

router = APIRouter(prefix="/crm/oportunidades", tags=["CRM - Oportunidades de Venta"])


@router.post("/", response_model=OportunidadVentaOut, status_code=status.HTTP_201_CREATED)
def crear_oportunidad(data: OportunidadVentaCreate, db: Session = Depends(get_db)):
    """Crea una nueva oportunidad de venta en el pipeline."""
    oportunidad = OportunidadVenta(**data.model_dump())
    db.add(oportunidad)
    db.commit()
    db.refresh(oportunidad)
    return oportunidad


@router.get("/", response_model=List[OportunidadVentaOut])
def listar_oportunidades(
    cliente_id: Optional[int] = Query(None),
    estado: Optional[EstadoOportunidad] = Query(None),
    temporada: Optional[str] = Query(None),
    responsable: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Lista oportunidades con filtros opcionales. Permite ver el pipeline completo."""
    q = db.query(OportunidadVenta)
    if cliente_id:
        q = q.filter(OportunidadVenta.cliente_id == cliente_id)
    if estado:
        q = q.filter(OportunidadVenta.estado == estado)
    if temporada:
        q = q.filter(OportunidadVenta.temporada == temporada)
    if responsable:
        q = q.filter(OportunidadVenta.responsable.ilike(f"%{responsable}%"))
    return q.order_by(OportunidadVenta.fecha_inicio.desc()).offset(skip).limit(limit).all()


@router.get("/pipeline", response_model=dict)
def ver_pipeline(temporada: Optional[str] = None, db: Session = Depends(get_db)):
    """
    Resumen del pipeline agrupado por estado.
    Muestra cantidad de oportunidades y valor estimado total por etapa.
    """
    q = db.query(OportunidadVenta)
    if temporada:
        q = q.filter(OportunidadVenta.temporada == temporada)
    oportunidades = q.all()

    pipeline = {}
    for estado in EstadoOportunidad:
        ops = [o for o in oportunidades if o.estado == estado]
        pipeline[estado.value] = {
            "cantidad": len(ops),
            "valor_total_estimado": sum(
                (o.valor_total_estimado or 0) for o in ops
            ),
            "volumen_total_kg": sum(
                (o.volumen_estimado_kg or 0) for o in ops
            ),
        }
    return pipeline


@router.get("/{oportunidad_id}", response_model=OportunidadVentaOut)
def obtener_oportunidad(oportunidad_id: int, db: Session = Depends(get_db)):
    """Obtiene el detalle de una oportunidad de venta."""
    op = db.query(OportunidadVenta).filter(OportunidadVenta.id == oportunidad_id).first()
    if not op:
        raise HTTPException(status_code=404, detail="Oportunidad no encontrada")
    return op


@router.put("/{oportunidad_id}", response_model=OportunidadVentaOut)
def actualizar_oportunidad(
    oportunidad_id: int, data: OportunidadVentaUpdate, db: Session = Depends(get_db)
):
    """Actualiza el estado u otros datos de una oportunidad."""
    op = db.query(OportunidadVenta).filter(OportunidadVenta.id == oportunidad_id).first()
    if not op:
        raise HTTPException(status_code=404, detail="Oportunidad no encontrada")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(op, field, value)
    db.commit()
    db.refresh(op)
    return op


@router.delete("/{oportunidad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_oportunidad(oportunidad_id: int, db: Session = Depends(get_db)):
    """Elimina una oportunidad de venta."""
    op = db.query(OportunidadVenta).filter(OportunidadVenta.id == oportunidad_id).first()
    if not op:
        raise HTTPException(status_code=404, detail="Oportunidad no encontrada")
    db.delete(op)
    db.commit()
