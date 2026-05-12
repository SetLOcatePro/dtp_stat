"""
/api/map — эндпоинты картограммы
"""

from fastapi import APIRouter, HTTPException, Query
from app.schemas.schemas import MapRequest, MapResponse
from app.services.gibdd_service import gibdd_service

router = APIRouter()


@router.post(
    "/getMainMapData",
    response_model=dict,
    summary="Данные для картограммы",
    description="""
    Основной эндпоинт карты. Принимает фильтры и возвращает данные по регионам.
    
    **pok**: 1=ДТП, 2=Погибшие, 3=Раненые  
    **region**: 877=вся Россия, иначе код региона  
    **date**: формат `["MONTHS:4.2026"]`
    """
)
async def get_main_map_data(body: MapRequest):
    try:
        data = await gibdd_service.get_map_data(
            maptype=body.maptype,
            region=body.region,
            date=body.date,
            pok=body.pok,
        )
        return data
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Ошибка получения данных: {str(e)}")


@router.get(
    "/regions-geojson",
    summary="GeoJSON границы регионов",
    description="Возвращает GeoJSON с границами всех регионов РФ для рендера на карте"
)
async def get_regions_geojson(
    simplify: float = Query(0.01, description="Степень упрощения геометрии (0.001 - 0.1)")
):
    """
    TODO: после заполнения БД — возвращать реальные полигоны из PostGIS.
    Пока возвращает заглушку.
    """
    return {
        "type": "FeatureCollection",
        "features": [],
        "note": "GeoJSON будет доступен после загрузки геометрии в БД"
    }


@router.get(
    "/heatmap",
    summary="Данные тепловой карты",
    description="Точки ДТП для построения heatmap (кластеризованные)"
)
async def get_heatmap_data(
    region: str = Query("877", description="Код региона"),
    year:   int = Query(...,   description="Год"),
    month:  int = Query(...,   description="Месяц"),
):
    """
    TODO: запрос из PostGIS с кластеризацией ST_ClusterDBSCAN
    """
    return {
        "type": "FeatureCollection",
        "features": [],
        "period": f"{month}.{year}",
        "region": region
    }
