from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import productores, predios, labores, fitosanitarios, recomendaciones
from app.routers import clientes, oportunidades, pedidos, actividades_venta, crm_dashboard

# Crear todas las tablas al iniciar
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Almundo - Sistema de Gestión Agrícola y CRM de Ventas",
    description=(
        "API para el seguimiento de labores culturales, gestión fitosanitaria "
        "y CRM de ventas de productores frutícolas de exportación.\n\n"
        "## Módulos Agrícolas\n"
        "- **Productores**: Gestión de productores y sus datos de contacto\n"
        "- **Predios**: Cuarteles y campos de cada productor\n"
        "- **Labores Culturales**: Podas, raleos, riegos, cosechas y fertilizaciones\n"
        "- **Fitosanitarios**: Catálogo de productos, registros de aplicación y cuaderno digital\n"
        "- **Recomendaciones**: Emisión y seguimiento de recomendaciones técnicas\n\n"
        "## CRM - Gestión de Ventas\n"
        "- **Clientes**: Importadores, distribuidores y compradores de fruta\n"
        "- **Oportunidades**: Pipeline comercial con etapas y probabilidades\n"
        "- **Pedidos**: Contratos de venta con líneas de detalle por especie/calibre\n"
        "- **Actividades**: Seguimiento de llamadas, reuniones, emails y visitas\n"
        "- **Dashboard**: Reportes de ventas, conversión y actividad comercial\n"
    ),
    version="2.0.0",
    contact={"name": "Almundo Exportadora de Frutas"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers agrícolas ────────────────────────
app.include_router(productores.router)
app.include_router(predios.router)
app.include_router(labores.router)
app.include_router(fitosanitarios.productos_router)
app.include_router(fitosanitarios.aplicaciones_router)
app.include_router(recomendaciones.router)

# ── Routers CRM ─────────────────────────────
app.include_router(clientes.router)
app.include_router(oportunidades.router)
app.include_router(pedidos.router)
app.include_router(actividades_venta.router)
app.include_router(crm_dashboard.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "sistema": "Almundo - Gestión Agrícola y CRM de Ventas",
        "version": "2.0.0",
        "docs": "/docs",
        "modulos_agricolas": [
            "productores",
            "predios",
            "labores-culturales",
            "productos-fitosanitarios",
            "aplicaciones-fitosanitarias",
            "recomendaciones",
        ],
        "modulos_crm": [
            "crm/clientes",
            "crm/oportunidades",
            "crm/pedidos",
            "crm/actividades",
            "crm/dashboard",
        ],
    }
