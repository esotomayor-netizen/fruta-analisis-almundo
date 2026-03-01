from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(tags=["Fitosanitarios"])


# ──────────────────────────────────────────────
# CATÁLOGO DE PRODUCTOS FITOSANITARIOS
# ──────────────────────────────────────────────

productos_router = APIRouter(prefix="/productos-fitosanitarios")


@productos_router.get("/", response_model=List[schemas.ProductoFitosanitarioOut])
def listar_productos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    nombre: Optional[str] = Query(None, description="Filtrar por nombre comercial"),
    categoria: Optional[str] = Query(None, description="Filtrar por categoría (fungicida, insecticida, etc.)"),
    ingrediente: Optional[str] = Query(None, description="Filtrar por ingrediente activo"),
    db: Session = Depends(get_db),
):
    """Lista el catálogo de productos fitosanitarios disponibles."""
    q = db.query(models.ProductoFitosanitario)
    if nombre:
        q = q.filter(models.ProductoFitosanitario.nombre_comercial.ilike(f"%{nombre}%"))
    if categoria:
        q = q.filter(models.ProductoFitosanitario.categoria.ilike(f"%{categoria}%"))
    if ingrediente:
        q = q.filter(models.ProductoFitosanitario.ingrediente_activo.ilike(f"%{ingrediente}%"))
    return q.order_by(models.ProductoFitosanitario.nombre_comercial).offset(skip).limit(limit).all()


@productos_router.post("/", response_model=schemas.ProductoFitosanitarioOut, status_code=201)
def crear_producto(payload: schemas.ProductoFitosanitarioCreate, db: Session = Depends(get_db)):
    """Agrega un producto al catálogo fitosanitario."""
    producto = models.ProductoFitosanitario(**payload.model_dump())
    db.add(producto)
    db.commit()
    db.refresh(producto)
    return producto


@productos_router.get("/{producto_id}", response_model=schemas.ProductoFitosanitarioOut)
def obtener_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = db.query(models.ProductoFitosanitario).filter(
        models.ProductoFitosanitario.id == producto_id
    ).first()
    if not producto:
        raise HTTPException(404, detail="Producto no encontrado")
    return producto


@productos_router.put("/{producto_id}", response_model=schemas.ProductoFitosanitarioOut)
def actualizar_producto(
    producto_id: int,
    payload: schemas.ProductoFitosanitarioUpdate,
    db: Session = Depends(get_db),
):
    producto = db.query(models.ProductoFitosanitario).filter(
        models.ProductoFitosanitario.id == producto_id
    ).first()
    if not producto:
        raise HTTPException(404, detail="Producto no encontrado")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(producto, key, value)
    db.commit()
    db.refresh(producto)
    return producto


@productos_router.delete("/{producto_id}", status_code=204)
def eliminar_producto(producto_id: int, db: Session = Depends(get_db)):
    producto = db.query(models.ProductoFitosanitario).filter(
        models.ProductoFitosanitario.id == producto_id
    ).first()
    if not producto:
        raise HTTPException(404, detail="Producto no encontrado")
    db.delete(producto)
    db.commit()


# ──────────────────────────────────────────────
# APLICACIONES FITOSANITARIAS (REGISTROS REALES)
# ──────────────────────────────────────────────

aplicaciones_router = APIRouter(prefix="/aplicaciones-fitosanitarias")


@aplicaciones_router.get("/", response_model=List[schemas.AplicacionFitosanitariaOut])
def listar_aplicaciones(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    predio_id: Optional[int] = Query(None, description="Filtrar por predio"),
    producto_id: Optional[int] = Query(None, description="Filtrar por producto"),
    fecha_desde: Optional[date] = Query(None, description="Fecha inicio (YYYY-MM-DD)"),
    fecha_hasta: Optional[date] = Query(None, description="Fecha fin (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
):
    """Lista aplicaciones fitosanitarias registradas."""
    q = db.query(models.AplicacionFitosanitaria)
    if predio_id:
        q = q.filter(models.AplicacionFitosanitaria.predio_id == predio_id)
    if producto_id:
        q = q.filter(models.AplicacionFitosanitaria.producto_id == producto_id)
    if fecha_desde:
        q = q.filter(models.AplicacionFitosanitaria.fecha_aplicacion >= fecha_desde)
    if fecha_hasta:
        q = q.filter(models.AplicacionFitosanitaria.fecha_aplicacion <= fecha_hasta)
    return q.order_by(models.AplicacionFitosanitaria.fecha_aplicacion.desc()).offset(skip).limit(limit).all()


@aplicaciones_router.post("/", response_model=schemas.AplicacionFitosanitariaOut, status_code=201)
def registrar_aplicacion(payload: schemas.AplicacionFitosanitariaCreate, db: Session = Depends(get_db)):
    """
    Registra una aplicación fitosanitaria real en un predio.

    Incluye: fecha, motivo, dosis, mojamiento (litros/ha) y condiciones climáticas.
    """
    predio = db.query(models.Predio).filter(models.Predio.id == payload.predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")
    producto = db.query(models.ProductoFitosanitario).filter(
        models.ProductoFitosanitario.id == payload.producto_id
    ).first()
    if not producto:
        raise HTTPException(404, detail="Producto fitosanitario no encontrado")

    aplicacion = models.AplicacionFitosanitaria(**payload.model_dump())
    db.add(aplicacion)
    db.commit()
    db.refresh(aplicacion)
    return aplicacion


@aplicaciones_router.get("/{aplicacion_id}", response_model=schemas.AplicacionFitosanitariaOut)
def obtener_aplicacion(aplicacion_id: int, db: Session = Depends(get_db)):
    aplicacion = db.query(models.AplicacionFitosanitaria).filter(
        models.AplicacionFitosanitaria.id == aplicacion_id
    ).first()
    if not aplicacion:
        raise HTTPException(404, detail="Aplicación no encontrada")
    return aplicacion


@aplicaciones_router.put("/{aplicacion_id}", response_model=schemas.AplicacionFitosanitariaOut)
def actualizar_aplicacion(
    aplicacion_id: int,
    payload: schemas.AplicacionFitosanitariaUpdate,
    db: Session = Depends(get_db),
):
    aplicacion = db.query(models.AplicacionFitosanitaria).filter(
        models.AplicacionFitosanitaria.id == aplicacion_id
    ).first()
    if not aplicacion:
        raise HTTPException(404, detail="Aplicación no encontrada")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(aplicacion, key, value)
    db.commit()
    db.refresh(aplicacion)
    return aplicacion


@aplicaciones_router.delete("/{aplicacion_id}", status_code=204)
def eliminar_aplicacion(aplicacion_id: int, db: Session = Depends(get_db)):
    aplicacion = db.query(models.AplicacionFitosanitaria).filter(
        models.AplicacionFitosanitaria.id == aplicacion_id
    ).first()
    if not aplicacion:
        raise HTTPException(404, detail="Aplicación no encontrada")
    db.delete(aplicacion)
    db.commit()


@aplicaciones_router.get("/cuaderno/{predio_id}")
def cuaderno_aplicaciones(
    predio_id: int,
    fecha_desde: Optional[date] = Query(None),
    fecha_hasta: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Genera el cuaderno de aplicaciones fitosanitarias de un predio.
    Formato listo para auditorías y certificaciones de exportación.
    """
    predio = db.query(models.Predio).filter(models.Predio.id == predio_id).first()
    if not predio:
        raise HTTPException(404, detail="Predio no encontrado")

    q = db.query(models.AplicacionFitosanitaria).filter(
        models.AplicacionFitosanitaria.predio_id == predio_id
    )
    if fecha_desde:
        q = q.filter(models.AplicacionFitosanitaria.fecha_aplicacion >= fecha_desde)
    if fecha_hasta:
        q = q.filter(models.AplicacionFitosanitaria.fecha_aplicacion <= fecha_hasta)

    aplicaciones = q.order_by(models.AplicacionFitosanitaria.fecha_aplicacion).all()

    return {
        "predio": {
            "id": predio.id,
            "nombre": predio.nombre,
            "especie": predio.especie,
            "variedad": predio.variedad,
            "superficie_ha": predio.superficie_ha,
            "productor": predio.productor.nombre,
        },
        "periodo": {
            "desde": str(fecha_desde) if fecha_desde else None,
            "hasta": str(fecha_hasta) if fecha_hasta else None,
        },
        "total_aplicaciones": len(aplicaciones),
        "aplicaciones": [
            {
                "id": a.id,
                "fecha": str(a.fecha_aplicacion),
                "cuartel": a.cuartel,
                "producto": a.producto.nombre_comercial,
                "ingrediente_activo": a.producto.ingrediente_activo,
                "categoria": a.producto.categoria,
                "motivo": a.motivo,
                "dosis": a.dosis,
                "mojamiento_lts_ha": a.mojamiento_lts_ha,
                "superficie_aplicada_ha": a.superficie_aplicada_ha,
                "periodo_carencia_dias": a.producto.periodo_carencia_dias,
                "ejecutor": a.ejecutor,
                "condicion_climatica": a.condicion_climatica,
                "observaciones": a.observaciones,
            }
            for a in aplicaciones
        ],
    }
