"""blog-cms-api: API única del CMS (blog + landing).

Endpoints:
  /api/v1/articles       -> Blog: artículos (crear, listar, obtener, editar, publicar, despublicar, eliminar)
  /api/v1/categories     -> Blog: listado de categorías
  /api/v1/landing/{tipo} -> Landing: proyectos, eventos, certificaciones
  /api/v1/sites          -> Gestión de sitios
  /api/v1/analytics      -> Métricas de visitas
  /api/v1/images         -> Imágenes

Documentación interactiva: http://localhost:8000/docs
Estado del servicio: http://localhost:8000/health
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .api.v1 import analytics, blog, images, landing, sites
from .db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="blog-cms-api",
    version="2.0.0",
    description="API única del CMS: gestiona los artículos del blog y el contenido de la landing profesional "
    "(proyectos, eventos y certificaciones), entrega al pipeline estático lo que está publicado y recoge "
    "las métricas de visitas de ambos sitios. No sirve contenido a los visitantes.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins(),
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(blog.router)
app.include_router(landing.router)
app.include_router(images.router)
app.include_router(sites.router)
app.include_router(analytics.router)


@app.get("/health", tags=["Sistema"], summary="Estado del servicio")
def health():
    return {"status": "ok"}


@app.get("/api/v1/system/status", tags=["Sistema"], summary="Estado de la conexión con los sitios")
def system_status():
    """Dice si están configuradas las rutas que el CMS reescribe (no revela las rutas)."""
    return {
        "blog_file_configured": config.posts_js_path() is not None,
        "landing_file_configured": config.landing_js_path() is not None,
        "webhook_configured": config.webhook_url() is not None,
        "images_url_prefix": config.images_url_prefix(),
    }
