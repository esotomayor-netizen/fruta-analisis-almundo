"""Router CRM: Pedidos y contratos de venta de fruta."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Pedido, DetallePedido, EstadoPedido
from app.schemas import (
    PedidoCreate,
    PedidoUpdate,
    PedidoOut,
    DetallePedidoCreate,
    DetallePedidoOut,
)

router = APIRouter(prefix="/crm/pedidos", tags=["CRM - Pedidos"])


@router.post("/", response_model=PedidoOut, status_code=status.HTTP_201_CREATED)
def crear_pedido(data: PedidoCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo pedido/contrato de venta.
    Puede incluir líneas de detalle (especie, variedad, calibre, kg, precio).
    """
    detalles_data = data.model_dump(exclude_unset=True).pop("detalles", [])
    pedido_data = data.model_dump(exclude={"detalles"})
    pedido = Pedido(**pedido_data)
    db.add(pedido)
    db.flush()  # obtener el id antes del commit

    for det in (detalles_data or []):
        db.add(DetallePedido(pedido_id=pedido.id, **det))

    db.commit()
    db.refresh(pedido)
    return pedido


@router.get("/", response_model=List[PedidoOut])
def listar_pedidos(
    cliente_id: Optional[int] = Query(None),
    estado: Optional[EstadoPedido] = Query(None),
    responsable: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Lista pedidos con filtros opcionales."""
    q = db.query(Pedido)
    if cliente_id:
        q = q.filter(Pedido.cliente_id == cliente_id)
    if estado:
        q = q.filter(Pedido.estado == estado)
    if responsable:
        q = q.filter(Pedido.responsable.ilike(f"%{responsable}%"))
    return q.order_by(Pedido.fecha_pedido.desc()).offset(skip).limit(limit).all()


@router.get("/{pedido_id}", response_model=PedidoOut)
def obtener_pedido(pedido_id: int, db: Session = Depends(get_db)):
    """Obtiene el detalle completo de un pedido, incluyendo sus líneas."""
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido


@router.put("/{pedido_id}", response_model=PedidoOut)
def actualizar_pedido(pedido_id: int, data: PedidoUpdate, db: Session = Depends(get_db)):
    """Actualiza el estado u otros campos de un pedido."""
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(pedido, field, value)
    db.commit()
    db.refresh(pedido)
    return pedido


@router.delete("/{pedido_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_pedido(pedido_id: int, db: Session = Depends(get_db)):
    """Elimina un pedido y todos sus detalles."""
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    db.delete(pedido)
    db.commit()


# ── Detalles dentro de un pedido ────────────────────────────

@router.post("/{pedido_id}/detalles", response_model=DetallePedidoOut, status_code=status.HTTP_201_CREATED)
def agregar_detalle(pedido_id: int, data: DetallePedidoCreate, db: Session = Depends(get_db)):
    """Agrega una línea de detalle a un pedido existente."""
    pedido = db.query(Pedido).filter(Pedido.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    detalle = DetallePedido(pedido_id=pedido_id, **data.model_dump())
    db.add(detalle)
    db.commit()
    db.refresh(detalle)
    return detalle


@router.delete("/{pedido_id}/detalles/{detalle_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_detalle(pedido_id: int, detalle_id: int, db: Session = Depends(get_db)):
    """Elimina una línea de detalle de un pedido."""
    detalle = (
        db.query(DetallePedido)
        .filter(DetallePedido.id == detalle_id, DetallePedido.pedido_id == pedido_id)
        .first()
    )
    if not detalle:
        raise HTTPException(status_code=404, detail="Detalle no encontrado")
    db.delete(detalle)
    db.commit()
