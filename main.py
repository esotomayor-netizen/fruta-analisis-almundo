from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import productores, predios, labores, fitosanitarios, recomendaciones

# Crear todas las tablas al iniciar
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Almundo - Sistema de Gestión Agrícola",
    description=(
        "API para el seguimiento de labores culturales y gestión fitosanitaria "
        "de productores frutícolas de exportación.\n\n"
        "## Módulos\n"
        "- **Productores**: Gestión de productores y sus datos de contacto\n"
        "- **Predios**: Cuarteles y campos de cada productor\n"
        "- **Labores Culturales**: Podas, raleos, riegos, cosechas y fertilizaciones\n"
        "- **Fitosanitarios**: Catálogo de productos, registros de aplicación y cuaderno digital\n"
        "- **Recomendaciones**: Emisión y seguimiento de recomendaciones técnicas\n"
    ),
    version="1.0.0",
    contact={"name": "Almundo Exportadora de Frutas"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers
app.include_router(productores.router)
app.include_router(predios.router)
app.include_router(labores.router)
app.include_router(fitosanitarios.productos_router)
app.include_router(fitosanitarios.aplicaciones_router)
app.include_router(recomendaciones.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "sistema": "Almundo - Gestión Agrícola",
        "version": "1.0.0",
        "docs": "/docs",
        "modulos": [
            "productores",
            "predios",
            "labores-culturales",
            "productos-fitosanitarios",
            "aplicaciones-fitosanitarias",
            "recomendaciones",
        ],
    }
