from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import map_router, regions_router, stats_router
from app.core.config import settings

app = FastAPI(
    title="ДТП Аналитика API",
    description="API для анализа дорожно-транспортных происшествий РФ",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS — разрешаем фронтенду обращаться к нам
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(map_router.router,     prefix="/api/map",     tags=["Карта"])
app.include_router(regions_router.router, prefix="/api/regions", tags=["Регионы"])
app.include_router(stats_router.router,   prefix="/api/stats",   tags=["Статистика"])


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "service": "ДТП Аналитика API v1.0"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
