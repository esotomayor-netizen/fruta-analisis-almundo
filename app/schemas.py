from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator
from app.models import TipoLabor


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
