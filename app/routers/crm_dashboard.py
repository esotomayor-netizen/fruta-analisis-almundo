"""Router CRM: Dashboard y reportes de ventas."""
from typing import Optional
from datetime import date
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Cliente, OportunidadVenta, Pedido, DetallePedido,
    ActividadVenta, EstadoOportunidad, EstadoPedido,
)

router = APIRouter(prefix="/crm/dashboard", tags=["CRM - Dashboard"])


@router.get("/resumen")
def resumen_crm(db: Session = Depends(get_db)):
    """
    Resumen ejecutivo del CRM:
    - Totales de clientes, oportunidades y pedidos
    - Valor estimado del pipeline activo
    - Pedidos confirmados / despachados / entregados
    """
    total_clientes = db.query(func.count(Cliente.id)).filter(Cliente.activo == 1).scalar()
    total_oportunidades = db.query(func.count(OportunidadVenta.id)).scalar()

    # Pipeline activo (excluir ganadas/perdidas)
    estados_activos = [
        EstadoOportunidad.prospecto,
        EstadoOportunidad.contactado,
        EstadoOportunidad.propuesta_enviada,
        EstadoOportunidad.negociacion,
    ]
    pipeline = (
        db.query(
            func.count(OportunidadVenta.id),
            func.sum(OportunidadVenta.valor_total_estimado),
            func.sum(OportunidadVenta.volumen_estimado_kg),
        )
        .filter(OportunidadVenta.estado.in_(estados_activos))
        .first()
    )

    # Pedidos por estado
    pedidos_por_estado = (
        db.query(Pedido.estado, func.count(Pedido.id))
        .group_by(Pedido.estado)
        .all()
    )

    # Valor total pedidos confirmados o superiores
    estados_pedido_activos = [
        EstadoPedido.confirmado,
        EstadoPedido.en_proceso,
        EstadoPedido.despachado,
        EstadoPedido.entregado,
    ]
    valor_pedidos = (
        db.query(func.sum(DetallePedido.subtotal))
        .join(Pedido)
        .filter(Pedido.estado.in_(estados_pedido_activos))
        .scalar()
    )

    return {
        "clientes_activos": total_clientes,
        "total_oportunidades": total_oportunidades,
        "pipeline_activo": {
            "cantidad_oportunidades": pipeline[0] or 0,
            "valor_estimado_usd": round(pipeline[1] or 0, 2),
            "volumen_estimado_kg": round(pipeline[2] or 0, 2),
        },
        "pedidos_por_estado": {e.value: c for e, c in pedidos_por_estado},
        "valor_pedidos_activos_usd": round(valor_pedidos or 0, 2),
    }


@router.get("/ventas-por-cliente")
def ventas_por_cliente(
    temporada: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Ranking de clientes por valor de oportunidades ganadas (o en pipeline).
    """
    q = (
        db.query(
            Cliente.razon_social,
            Cliente.pais,
            func.count(OportunidadVenta.id).label("num_oportunidades"),
            func.sum(OportunidadVenta.valor_total_estimado).label("valor_total"),
            func.sum(OportunidadVenta.volumen_estimado_kg).label("volumen_total_kg"),
        )
        .join(OportunidadVenta, OportunidadVenta.cliente_id == Cliente.id)
        .group_by(Cliente.id, Cliente.razon_social, Cliente.pais)
        .order_by(func.sum(OportunidadVenta.valor_total_estimado).desc())
    )
    if temporada:
        q = q.filter(OportunidadVenta.temporada == temporada)

    resultados = q.all()
    return [
        {
            "cliente": r.razon_social,
            "pais": r.pais,
            "num_oportunidades": r.num_oportunidades,
            "valor_total_usd": round(r.valor_total or 0, 2),
            "volumen_total_kg": round(r.volumen_total_kg or 0, 2),
        }
        for r in resultados
    ]


@router.get("/ventas-por-especie")
def ventas_por_especie(
    temporada: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Volumen y valor estimado agrupado por especie frutal."""
    q = (
        db.query(
            OportunidadVenta.especie,
            OportunidadVenta.variedad,
            func.count(OportunidadVenta.id).label("num_oportunidades"),
            func.sum(OportunidadVenta.volumen_estimado_kg).label("volumen_kg"),
            func.sum(OportunidadVenta.valor_total_estimado).label("valor_usd"),
        )
        .group_by(OportunidadVenta.especie, OportunidadVenta.variedad)
        .order_by(func.sum(OportunidadVenta.volumen_estimado_kg).desc())
    )
    if temporada:
        q = q.filter(OportunidadVenta.temporada == temporada)

    resultados = q.all()
    return [
        {
            "especie": r.especie,
            "variedad": r.variedad,
            "num_oportunidades": r.num_oportunidades,
            "volumen_kg": round(r.volumen_kg or 0, 2),
            "valor_usd": round(r.valor_usd or 0, 2),
        }
        for r in resultados
    ]


@router.get("/tasa-conversion")
def tasa_conversion(
    temporada: Optional[str] = Query(None),
    responsable: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Tasa de conversión del pipeline:
    oportunidades ganadas vs. total cerradas (ganadas + perdidas).
    """
    q = db.query(OportunidadVenta)
    if temporada:
        q = q.filter(OportunidadVenta.temporada == temporada)
    if responsable:
        q = q.filter(OportunidadVenta.responsable.ilike(f"%{responsable}%"))

    todas = q.all()
    ganadas = [o for o in todas if o.estado == EstadoOportunidad.ganada]
    perdidas = [o for o in todas if o.estado == EstadoOportunidad.perdida]
    cerradas = ganadas + perdidas

    tasa = (len(ganadas) / len(cerradas) * 100) if cerradas else 0

    return {
        "total_oportunidades": len(todas),
        "ganadas": len(ganadas),
        "perdidas": len(perdidas),
        "tasa_conversion_pct": round(tasa, 1),
        "valor_ganado_usd": round(
            sum(o.valor_total_estimado or 0 for o in ganadas), 2
        ),
        "valor_perdido_usd": round(
            sum(o.valor_total_estimado or 0 for o in perdidas), 2
        ),
    }


@router.get("/actividad-reciente")
def actividad_reciente(
    dias: int = Query(30, description="Últimos N días"),
    db: Session = Depends(get_db),
):
    """Resumen de actividades comerciales en los últimos N días."""
    from datetime import timedelta
    desde = date.today() - timedelta(days=dias)

    actividades = (
        db.query(ActividadVenta)
        .filter(ActividadVenta.fecha >= desde)
        .order_by(ActividadVenta.fecha.desc())
        .all()
    )

    por_tipo = {}
    for a in actividades:
        tipo = a.tipo_actividad.value
        por_tipo[tipo] = por_tipo.get(tipo, 0) + 1

    return {
        "periodo_dias": dias,
        "total_actividades": len(actividades),
        "por_tipo": por_tipo,
    }
