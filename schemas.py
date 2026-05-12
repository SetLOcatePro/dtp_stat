"""
Pydantic-схемы — валидация входящих запросов и формат ответов API
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Any
from datetime import datetime


# ────────────────────────────────────────────
#  MAP
# ────────────────────────────────────────────

class MapRequest(BaseModel):
    """Запрос данных для картограммы (аналог оригинального getMainMapData)"""
    maptype: int        = Field(1, description="Тип карты: 1=картограмма, 2=точечная")
    region:  str        = Field("877", description="Код региона, 877 = вся Россия")
    date:    str        = Field(..., description='Период: ["MONTHS:4.2026"]')
    pok:     str        = Field("1", description="Показатель: 1=ДТП, 2=Погибшие, 3=Раненые")

    @validator("pok")
    def pok_valid(cls, v):
        if v not in ("1", "2", "3"):
            raise ValueError("pok должен быть '1', '2' или '3'")
        return v


class RegionMapData(BaseModel):
    """Данные одного региона для картограммы"""
    region_code:    str
    region_name:    str
    dtp_count:      int
    dead_count:     int
    hurt_count:     int
    severity_ratio: Optional[float] = None
    centroid_lat:   Optional[float] = None
    centroid_lon:   Optional[float] = None
    color:          Optional[str]   = None  # hex-цвет для рендера


class MapResponse(BaseModel):
    """Ответ картограммы"""
    regionname:     str
    period:         str
    indicator:      str
    regions:        List[RegionMapData]
    total_dtp:      int
    total_dead:     int
    total_hurt:     int


# ────────────────────────────────────────────
#  REGIONS
# ────────────────────────────────────────────

class RegionBase(BaseModel):
    code:               str
    name:               str
    full_name:          Optional[str]
    federal_district:   Optional[str]


class RegionOut(RegionBase):
    id:             int
    population:     Optional[int]
    centroid_lat:   Optional[float]
    centroid_lon:   Optional[float]

    class Config:
        from_attributes = True


class RegionListResponse(BaseModel):
    total:   int
    regions: List[RegionOut]


# ────────────────────────────────────────────
#  STATS
# ────────────────────────────────────────────

class StatsRequest(BaseModel):
    """Запрос статистики для графика"""
    region_code:    str     = Field("877", description="Код региона")
    year:           int     = Field(..., description="Год")
    month:          Optional[int] = Field(None, description="Месяц (если нужен один месяц)")


class MonthlyStatOut(BaseModel):
    year:           int
    month:          int
    month_name:     str
    dtp_count:      int
    dead_count:     int
    hurt_count:     int
    severity_ratio: Optional[float]

    class Config:
        from_attributes = True


class StatsResponse(BaseModel):
    """Ответ статистики — данные для графика"""
    region_code:    str
    region_name:    str
    year:           int
    data:           List[MonthlyStatOut]
    totals: dict    # { dtp: X, dead: Y, hurt: Z }


# ────────────────────────────────────────────
#  ACCIDENT (точечная карта)
# ────────────────────────────────────────────

class AccidentPoint(BaseModel):
    """Одна точка ДТП для карты"""
    id:             int
    lat:            float
    lon:            float
    accident_date:  str
    accident_type:  Optional[str]
    dead_count:     int
    hurt_count:     int
    address:        Optional[str]


class AccidentPointsResponse(BaseModel):
    """GeoJSON-совместимый ответ для точечной карты"""
    type:       str = "FeatureCollection"
    features:   List[dict]
    total:      int
    period:     str


# ────────────────────────────────────────────
#  ОБЩИЕ
# ────────────────────────────────────────────

class ErrorResponse(BaseModel):
    detail: str
    code:   Optional[str] = None


class SuccessResponse(BaseModel):
    message: str
    data:    Optional[Any] = None
