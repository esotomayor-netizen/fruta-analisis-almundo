from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime,
    ForeignKey, Text, Enum as SAEnum
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class TipoLabor(str, enum.Enum):
    poda = "poda"
    raleo = "raleo"
    riego = "riego"
    cosecha = "cosecha"
    fertilizacion = "fertilizacion"
    otro = "otro"


class Productor(Base):
    __tablename__ = "productores"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    rut = Column(String(20), unique=True, index=True)
    email = Column(String(120))
    telefono = Column(String(30))
    direccion = Column(String(250))
    created_at = Column(DateTime, default=datetime.utcnow)

    predios = relationship("Predio", back_populates="productor", cascade="all, delete-orphan")


class Predio(Base):
    __tablename__ = "predios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(150), nullable=False)
    ubicacion = Column(String(250))
    superficie_ha = Column(Float)
    especie = Column(String(100))   # Manzano, Cerezo, Vid, etc.
    variedad = Column(String(100))  # Fuji, Lapins, Carmenere, etc.
    productor_id = Column(Integer, ForeignKey("productores.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    productor = relationship("Productor", back_populates="predios")
    labores = relationship("LaborCultural", back_populates="predio", cascade="all, delete-orphan")
    aplicaciones = relationship("AplicacionFitosanitaria", back_populates="predio", cascade="all, delete-orphan")
    recomendaciones = relationship("Recomendacion", back_populates="predio", cascade="all, delete-orphan")


class LaborCultural(Base):
    __tablename__ = "labores_culturales"

    id = Column(Integer, primary_key=True, index=True)
    predio_id = Column(Integer, ForeignKey("predios.id"), nullable=False)
    tipo_labor = Column(SAEnum(TipoLabor), nullable=False)
    fecha = Column(Date, nullable=False)
    cuartel = Column(String(100))           # Sector / cuartel del predio
    superficie_trabajada_ha = Column(Float) # Hectáreas trabajadas en esta labor
    ejecutor = Column(String(150))          # Persona o empresa que realizó la labor
    descripcion = Column(Text)
    observaciones = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    predio = relationship("Predio", back_populates="labores")


class ProductoFitosanitario(Base):
    """Catálogo maestro de productos fitosanitarios."""
    __tablename__ = "productos_fitosanitarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre_comercial = Column(String(150), nullable=False, index=True)
    ingrediente_activo = Column(String(250))
    categoria = Column(String(100))          # Fungicida, Insecticida, Herbicida, etc.
    empresa_fabricante = Column(String(150))
    dosis_recomendada = Column(String(100))  # Ej: "2 cc/L" o "1.5 kg/ha"
    periodo_carencia_dias = Column(Integer)  # Días de carencia antes de cosecha
    lmr = Column(String(100))               # Límite Máximo de Residuo
    registro_sag = Column(String(50))       # Nro. registro SAG Chile
    created_at = Column(DateTime, default=datetime.utcnow)

    aplicaciones = relationship("AplicacionFitosanitaria", back_populates="producto")
    recomendaciones = relationship("Recomendacion", back_populates="producto")


class AplicacionFitosanitaria(Base):
    """Registro de aplicaciones reales de productos fitosanitarios en un predio."""
    __tablename__ = "aplicaciones_fitosanitarias"

    id = Column(Integer, primary_key=True, index=True)
    predio_id = Column(Integer, ForeignKey("predios.id"), nullable=False)
    producto_id = Column(Integer, ForeignKey("productos_fitosanitarios.id"), nullable=False)
    fecha_aplicacion = Column(Date, nullable=False)
    cuartel = Column(String(100))
    motivo = Column(Text, nullable=False)           # Plaga, enfermedad o razón
    dosis = Column(String(100), nullable=False)     # Dosis usada (ej: "2 cc/L")
    mojamiento_lts_ha = Column(Float)               # Litros de caldo por hectárea
    superficie_aplicada_ha = Column(Float)          # Hectáreas tratadas
    ejecutor = Column(String(150))
    condicion_climatica = Column(String(150))       # Viento, temperatura, etc.
    observaciones = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    predio = relationship("Predio", back_populates="aplicaciones")
    producto = relationship("ProductoFitosanitario", back_populates="aplicaciones")


class Recomendacion(Base):
    """Recomendaciones fitosanitarias emitidas a productores."""
    __tablename__ = "recomendaciones"

    id = Column(Integer, primary_key=True, index=True)
    # Puede ser para un predio específico o para todos (predio_id = None)
    predio_id = Column(Integer, ForeignKey("predios.id"), nullable=True)
    producto_id = Column(Integer, ForeignKey("productos_fitosanitarios.id"), nullable=False)
    fecha_emision = Column(Date, nullable=False)
    fecha_aplicacion_sugerida = Column(Date)
    motivo = Column(Text, nullable=False)
    dosis_recomendada = Column(String(100), nullable=False)
    mojamiento_recomendado_lts_ha = Column(Float)
    observaciones = Column(Text)
    emitida_por = Column(String(150))   # Técnico o agrónomo que emite
    created_at = Column(DateTime, default=datetime.utcnow)

    predio = relationship("Predio", back_populates="recomendaciones")
    producto = relationship("ProductoFitosanitario", back_populates="recomendaciones")


# ══════════════════════════════════════════════════════════════
#  CRM - GESTIÓN DE VENTAS
# ══════════════════════════════════════════════════════════════

class TipoCliente(str, enum.Enum):
    importador = "importador"
    distribuidor = "distribuidor"
    supermercado = "supermercado"
    mayorista = "mayorista"
    exportador = "exportador"
    otro = "otro"


class EstadoOportunidad(str, enum.Enum):
    prospecto = "prospecto"
    contactado = "contactado"
    propuesta_enviada = "propuesta_enviada"
    negociacion = "negociacion"
    ganada = "ganada"
    perdida = "perdida"


class EstadoPedido(str, enum.Enum):
    borrador = "borrador"
    confirmado = "confirmado"
    en_proceso = "en_proceso"
    despachado = "despachado"
    entregado = "entregado"
    cancelado = "cancelado"


class TipoActividad(str, enum.Enum):
    llamada = "llamada"
    reunion = "reunion"
    email = "email"
    visita = "visita"
    seguimiento = "seguimiento"
    otro = "otro"


class Cliente(Base):
    """Compradores, importadores y distribuidores de fruta."""
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    razon_social = Column(String(200), nullable=False, index=True)
    nombre_contacto = Column(String(150))
    tipo_cliente = Column(SAEnum(TipoCliente), nullable=False, default=TipoCliente.importador)
    pais = Column(String(100))
    ciudad = Column(String(100))
    email = Column(String(120))
    telefono = Column(String(50))
    rut_tax_id = Column(String(50))
    moneda = Column(String(10), default="USD")
    notas = Column(Text)
    activo = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    oportunidades = relationship("OportunidadVenta", back_populates="cliente", cascade="all, delete-orphan")
    pedidos = relationship("Pedido", back_populates="cliente", cascade="all, delete-orphan")
    actividades = relationship("ActividadVenta", back_populates="cliente", cascade="all, delete-orphan")


class OportunidadVenta(Base):
    """Pipeline de ventas: oportunidades comerciales en distintas etapas."""
    __tablename__ = "oportunidades_venta"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    titulo = Column(String(200), nullable=False)
    especie = Column(String(100))
    variedad = Column(String(100))
    temporada = Column(String(20))
    volumen_estimado_kg = Column(Float)
    precio_estimado_usd = Column(Float)
    valor_total_estimado = Column(Float)
    estado = Column(SAEnum(EstadoOportunidad), nullable=False, default=EstadoOportunidad.prospecto)
    fecha_inicio = Column(Date, nullable=False)
    fecha_cierre_estimada = Column(Date)
    probabilidad_pct = Column(Integer, default=50)
    responsable = Column(String(150))
    notas = Column(Text)
    motivo_perdida = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="oportunidades")
    pedidos = relationship("Pedido", back_populates="oportunidad")
    actividades = relationship("ActividadVenta", back_populates="oportunidad")


class Pedido(Base):
    """Pedidos / contratos de venta de fruta."""
    __tablename__ = "pedidos"

    id = Column(Integer, primary_key=True, index=True)
    numero_pedido = Column(String(50), unique=True, index=True, nullable=False)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    oportunidad_id = Column(Integer, ForeignKey("oportunidades_venta.id"), nullable=True)
    estado = Column(SAEnum(EstadoPedido), nullable=False, default=EstadoPedido.borrador)
    fecha_pedido = Column(Date, nullable=False)
    fecha_entrega_estimada = Column(Date)
    fecha_entrega_real = Column(Date)
    incoterm = Column(String(20))
    puerto_destino = Column(String(150))
    moneda = Column(String(10), default="USD")
    descuento_pct = Column(Float, default=0.0)
    notas = Column(Text)
    responsable = Column(String(150))
    created_at = Column(DateTime, default=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="pedidos")
    oportunidad = relationship("OportunidadVenta", back_populates="pedidos")
    detalles = relationship("DetallePedido", back_populates="pedido", cascade="all, delete-orphan")


class DetallePedido(Base):
    """Líneas de detalle de cada pedido (especie/variedad/calibre)."""
    __tablename__ = "detalles_pedido"

    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id"), nullable=False)
    especie = Column(String(100), nullable=False)
    variedad = Column(String(100))
    calibre = Column(String(50))
    cantidad_cajas = Column(Integer)
    peso_neto_kg = Column(Float)
    precio_unitario = Column(Float)
    unidad_precio = Column(String(20), default="kg")
    subtotal = Column(Float)
    notas = Column(Text)

    pedido = relationship("Pedido", back_populates="detalles")


class ActividadVenta(Base):
    """Registro de interacciones comerciales con clientes."""
    __tablename__ = "actividades_venta"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    oportunidad_id = Column(Integer, ForeignKey("oportunidades_venta.id"), nullable=True)
    tipo_actividad = Column(SAEnum(TipoActividad), nullable=False)
    fecha = Column(Date, nullable=False)
    asunto = Column(String(250), nullable=False)
    descripcion = Column(Text)
    resultado = Column(Text)
    proximo_paso = Column(Text)
    fecha_proximo_paso = Column(Date)
    responsable = Column(String(150))
    created_at = Column(DateTime, default=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="actividades")
    oportunidad = relationship("OportunidadVenta", back_populates="actividades")
