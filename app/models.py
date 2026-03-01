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
