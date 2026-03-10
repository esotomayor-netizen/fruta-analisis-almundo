"""Router CRM: Gestión de clientes (compradores/importadores)."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Cliente
from app.schemas import ClienteCreate, ClienteUpdate, ClienteOut, ClienteDetalle

router = APIRouter(prefix="/crm/clientes", tags=["CRM - Clientes"])


@router.post("/", response_model=ClienteOut, status_code=status.HTTP_201_CREATED)
def crear_cliente(data: ClienteCreate, db: Session = Depends(get_db)):
    """Registra un nuevo cliente (importador, distribuidor, etc.)."""
    cliente = Cliente(**data.model_dump())
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.get("/", response_model=List[ClienteOut])
def listar_clientes(
    activo: Optional[int] = Query(None, description="Filtrar por activo (1) o inactivo (0)"),
    pais: Optional[str] = Query(None, description="Filtrar por país"),
    tipo_cliente: Optional[str] = Query(None, description="Filtrar por tipo de cliente"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Lista todos los clientes con filtros opcionales."""
    q = db.query(Cliente)
    if activo is not None:
        q = q.filter(Cliente.activo == activo)
    if pais:
        q = q.filter(Cliente.pais.ilike(f"%{pais}%"))
    if tipo_cliente:
        q = q.filter(Cliente.tipo_cliente == tipo_cliente)
    return q.offset(skip).limit(limit).all()


@router.get("/{cliente_id}", response_model=ClienteDetalle)
def obtener_cliente(cliente_id: int, db: Session = Depends(get_db)):
    """Obtiene un cliente con todas sus oportunidades, pedidos y actividades."""
    cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return cliente


@router.put("/{cliente_id}", response_model=ClienteOut)
def actualizar_cliente(cliente_id: int, data: ClienteUpdate, db: Session = Depends(get_db)):
    """Actualiza los datos de un cliente."""
    cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(cliente, field, value)
    db.commit()
    db.refresh(cliente)
    return cliente


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_cliente(cliente_id: int, db: Session = Depends(get_db)):
    """Elimina un cliente y todo lo asociado."""
    cliente = db.query(Cliente).filter(Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    db.delete(cliente)
    db.commit()
