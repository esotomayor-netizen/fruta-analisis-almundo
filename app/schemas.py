from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator
from app.models import TipoLabor, TipoCliente, EstadoOportunidad, EstadoPedido, TipoActividad


# ──────────────────────────────────────────────
# PRODUCTOR
# ──────────────────────────────────────────────

class ProductorBase(BaseModel):
    nombre: str
    rut: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None


class ProductorCreate(ProductorBase):
    pass


class ProductorUpdate(BaseModel):
    nombre: Optional[str] = None
    rut: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    direccion: Optional[str] = None


class ProductorOut(ProductorBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductorDetalle(ProductorOut):
    predios: List["PredioOut"] = []


# ──────────────────────────────────────────────
# PREDIO
# ──────────────────────────────────────────────

class PredioBase(BaseModel):
    nombre: str
    ubicacion: Optional[str] = None
    superficie_ha: Optional[float] = None
    especie: Optional[str] = None
    variedad: Optional[str] = None


class PredioCreate(PredioBase):
    productor_id: int


class PredioUpdate(BaseModel):
    nombre: Optional[str] = None
    ubicacion: Optional[str] = None
    superficie_ha: Optional[float] = None
    especie: Optional[str] = None
    variedad: Optional[str] = None
    productor_id: Optional[int] = None


class PredioOut(PredioBase):
    id: int
    productor_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class PredioDetalle(PredioOut):
    productor: ProductorOut
    labores: List["LaborCulturalOut"] = []
    aplicaciones: List["AplicacionFitosanitariaOut"] = []
    recomendaciones: List["RecomendacionOut"] = []


# ──────────────────────────────────────────────
# LABOR CULTURAL
# ──────────────────────────────────────────────

class LaborCulturalBase(BaseModel):
    tipo_labor: TipoLabor
    fecha: date
    cuartel: Optional[str] = None
    superficie_trabajada_ha: Optional[float] = None
    ejecutor: Optional[str] = None
    descripcion: Optional[str] = None
    observaciones: Optional[str] = None


class LaborCulturalCreate(LaborCulturalBase):
    predio_id: int


class LaborCulturalUpdate(BaseModel):
    tipo_labor: Optional[TipoLabor] = None
    fecha: Optional[date] = None
    cuartel: Optional[str] = None
    superficie_trabajada_ha: Optional[float] = None
    ejecutor: Optional[str] = None
    descripcion: Optional[str] = None
    observaciones: Optional[str] = None


class LaborCulturalOut(LaborCulturalBase):
    id: int
    predio_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# PRODUCTO FITOSANITARIO
# ──────────────────────────────────────────────

class ProductoFitosanitarioBase(BaseModel):
    nombre_comercial: str
    ingrediente_activo: Optional[str] = None
    categoria: Optional[str] = None
    empresa_fabricante: Optional[str] = None
    dosis_recomendada: Optional[str] = None
    periodo_carencia_dias: Optional[int] = None
    lmr: Optional[str] = None
    registro_sag: Optional[str] = None


class ProductoFitosanitarioCreate(ProductoFitosanitarioBase):
    pass


class ProductoFitosanitarioUpdate(BaseModel):
    nombre_comercial: Optional[str] = None
    ingrediente_activo: Optional[str] = None
    categoria: Optional[str] = None
    empresa_fabricante: Optional[str] = None
    dosis_recomendada: Optional[str] = None
    periodo_carencia_dias: Optional[int] = None
    lmr: Optional[str] = None
    registro_sag: Optional[str] = None


class ProductoFitosanitarioOut(ProductoFitosanitarioBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# APLICACION FITOSANITARIA
# ──────────────────────────────────────────────

class AplicacionFitosanitariaBase(BaseModel):
    fecha_aplicacion: date
    cuartel: Optional[str] = None
    motivo: str
    dosis: str
    mojamiento_lts_ha: Optional[float] = None
    superficie_aplicada_ha: Optional[float] = None
    ejecutor: Optional[str] = None
    condicion_climatica: Optional[str] = None
    observaciones: Optional[str] = None


class AplicacionFitosanitariaCreate(AplicacionFitosanitariaBase):
    predio_id: int
    producto_id: int


class AplicacionFitosanitariaUpdate(BaseModel):
    fecha_aplicacion: Optional[date] = None
    cuartel: Optional[str] = None
    motivo: Optional[str] = None
    dosis: Optional[str] = None
    mojamiento_lts_ha: Optional[float] = None
    superficie_aplicada_ha: Optional[float] = None
    ejecutor: Optional[str] = None
    condicion_climatica: Optional[str] = None
    observaciones: Optional[str] = None


class AplicacionFitosanitariaOut(AplicacionFitosanitariaBase):
    id: int
    predio_id: int
    producto_id: int
    producto: Optional[ProductoFitosanitarioOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# RECOMENDACION
# ──────────────────────────────────────────────

class RecomendacionBase(BaseModel):
    fecha_emision: date
    fecha_aplicacion_sugerida: Optional[date] = None
    motivo: str
    dosis_recomendada: str
    mojamiento_recomendado_lts_ha: Optional[float] = None
    observaciones: Optional[str] = None
    emitida_por: Optional[str] = None


class RecomendacionCreate(RecomendacionBase):
    # predio_id es opcional: None = aplica a todos los predios
    predio_id: Optional[int] = None
    producto_id: int


class RecomendacionUpdate(BaseModel):
    predio_id: Optional[int] = None
    producto_id: Optional[int] = None
    fecha_emision: Optional[date] = None
    fecha_aplicacion_sugerida: Optional[date] = None
    motivo: Optional[str] = None
    dosis_recomendada: Optional[str] = None
    mojamiento_recomendado_lts_ha: Optional[float] = None
    observaciones: Optional[str] = None
    emitida_por: Optional[str] = None


class RecomendacionOut(RecomendacionBase):
    id: int
    predio_id: Optional[int] = None
    producto_id: int
    producto: Optional[ProductoFitosanitarioOut] = None
    predio: Optional[PredioOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# Resolver forward references
ProductorDetalle.model_rebuild()
PredioDetalle.model_rebuild()


# ══════════════════════════════════════════════════════════════
#  CRM - GESTIÓN DE VENTAS
# ══════════════════════════════════════════════════════════════

# ──────────────────────────────────────────────
# CLIENTE
# ──────────────────────────────────────────────

class ClienteBase(BaseModel):
    razon_social: str
    nombre_contacto: Optional[str] = None
    tipo_cliente: TipoCliente = TipoCliente.importador
    pais: Optional[str] = None
    ciudad: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    rut_tax_id: Optional[str] = None
    moneda: Optional[str] = "USD"
    notas: Optional[str] = None
    activo: Optional[int] = 1


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    razon_social: Optional[str] = None
    nombre_contacto: Optional[str] = None
    tipo_cliente: Optional[TipoCliente] = None
    pais: Optional[str] = None
    ciudad: Optional[str] = None
    email: Optional[str] = None
    telefono: Optional[str] = None
    rut_tax_id: Optional[str] = None
    moneda: Optional[str] = None
    notas: Optional[str] = None
    activo: Optional[int] = None


class ClienteOut(ClienteBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ClienteDetalle(ClienteOut):
    oportunidades: List["OportunidadVentaOut"] = []
    pedidos: List["PedidoOut"] = []
    actividades: List["ActividadVentaOut"] = []


# ──────────────────────────────────────────────
# OPORTUNIDAD DE VENTA
# ──────────────────────────────────────────────

class OportunidadVentaBase(BaseModel):
    titulo: str
    especie: Optional[str] = None
    variedad: Optional[str] = None
    temporada: Optional[str] = None
    volumen_estimado_kg: Optional[float] = None
    precio_estimado_usd: Optional[float] = None
    valor_total_estimado: Optional[float] = None
    estado: EstadoOportunidad = EstadoOportunidad.prospecto
    fecha_inicio: date
    fecha_cierre_estimada: Optional[date] = None
    probabilidad_pct: Optional[int] = 50
    responsable: Optional[str] = None
    notas: Optional[str] = None
    motivo_perdida: Optional[str] = None


class OportunidadVentaCreate(OportunidadVentaBase):
    cliente_id: int


class OportunidadVentaUpdate(BaseModel):
    titulo: Optional[str] = None
    especie: Optional[str] = None
    variedad: Optional[str] = None
    temporada: Optional[str] = None
    volumen_estimado_kg: Optional[float] = None
    precio_estimado_usd: Optional[float] = None
    valor_total_estimado: Optional[float] = None
    estado: Optional[EstadoOportunidad] = None
    fecha_inicio: Optional[date] = None
    fecha_cierre_estimada: Optional[date] = None
    probabilidad_pct: Optional[int] = None
    responsable: Optional[str] = None
    notas: Optional[str] = None
    motivo_perdida: Optional[str] = None


class OportunidadVentaOut(OportunidadVentaBase):
    id: int
    cliente_id: int
    cliente: Optional[ClienteOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# DETALLE DE PEDIDO
# ──────────────────────────────────────────────

class DetallePedidoBase(BaseModel):
    especie: str
    variedad: Optional[str] = None
    calibre: Optional[str] = None
    cantidad_cajas: Optional[int] = None
    peso_neto_kg: Optional[float] = None
    precio_unitario: Optional[float] = None
    unidad_precio: Optional[str] = "kg"
    subtotal: Optional[float] = None
    notas: Optional[str] = None


class DetallePedidoCreate(DetallePedidoBase):
    pass


class DetallePedidoUpdate(BaseModel):
    especie: Optional[str] = None
    variedad: Optional[str] = None
    calibre: Optional[str] = None
    cantidad_cajas: Optional[int] = None
    peso_neto_kg: Optional[float] = None
    precio_unitario: Optional[float] = None
    unidad_precio: Optional[str] = None
    subtotal: Optional[float] = None
    notas: Optional[str] = None


class DetallePedidoOut(DetallePedidoBase):
    id: int
    pedido_id: int

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# PEDIDO
# ──────────────────────────────────────────────

class PedidoBase(BaseModel):
    numero_pedido: str
    estado: EstadoPedido = EstadoPedido.borrador
    fecha_pedido: date
    fecha_entrega_estimada: Optional[date] = None
    fecha_entrega_real: Optional[date] = None
    incoterm: Optional[str] = None
    puerto_destino: Optional[str] = None
    moneda: Optional[str] = "USD"
    descuento_pct: Optional[float] = 0.0
    notas: Optional[str] = None
    responsable: Optional[str] = None


class PedidoCreate(PedidoBase):
    cliente_id: int
    oportunidad_id: Optional[int] = None
    detalles: Optional[List[DetallePedidoCreate]] = []


class PedidoUpdate(BaseModel):
    estado: Optional[EstadoPedido] = None
    fecha_entrega_estimada: Optional[date] = None
    fecha_entrega_real: Optional[date] = None
    incoterm: Optional[str] = None
    puerto_destino: Optional[str] = None
    moneda: Optional[str] = None
    descuento_pct: Optional[float] = None
    notas: Optional[str] = None
    responsable: Optional[str] = None


class PedidoOut(PedidoBase):
    id: int
    cliente_id: int
    oportunidad_id: Optional[int] = None
    cliente: Optional[ClienteOut] = None
    detalles: List[DetallePedidoOut] = []
    created_at: datetime

    model_config = {"from_attributes": True}


# ──────────────────────────────────────────────
# ACTIVIDAD DE VENTA
# ──────────────────────────────────────────────

class ActividadVentaBase(BaseModel):
    tipo_actividad: TipoActividad
    fecha: date
    asunto: str
    descripcion: Optional[str] = None
    resultado: Optional[str] = None
    proximo_paso: Optional[str] = None
    fecha_proximo_paso: Optional[date] = None
    responsable: Optional[str] = None


class ActividadVentaCreate(ActividadVentaBase):
    cliente_id: int
    oportunidad_id: Optional[int] = None


class ActividadVentaUpdate(BaseModel):
    tipo_actividad: Optional[TipoActividad] = None
    fecha: Optional[date] = None
    asunto: Optional[str] = None
    descripcion: Optional[str] = None
    resultado: Optional[str] = None
    proximo_paso: Optional[str] = None
    fecha_proximo_paso: Optional[date] = None
    responsable: Optional[str] = None


class ActividadVentaOut(ActividadVentaBase):
    id: int
    cliente_id: int
    oportunidad_id: Optional[int] = None
    cliente: Optional[ClienteOut] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# Resolver forward references CRM
ClienteDetalle.model_rebuild()
