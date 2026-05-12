"""
Модели БД — таблицы PostgreSQL + PostGIS

Структура:
  regions      — справочник регионов РФ (с геометрией)
  accidents    — каждое ДТП как отдельная запись
  monthly_stats — агрегированная статистика по месяцам/регионам
"""

from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime,
    ForeignKey, Index, Text, SmallInteger
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from geoalchemy2 import Geometry
from datetime import datetime
from app.core.database import Base


class Region(Base):
    """Регион / субъект РФ"""
    __tablename__ = "regions"

    id          = Column(Integer, primary_key=True)
    code        = Column(String(10), unique=True, nullable=False, index=True)  # '45', '78' и т.д.
    name        = Column(String(200), nullable=False)                          # 'Москва'
    full_name   = Column(String(300))                                          # 'город Москва'
    federal_district = Column(String(100))                                     # 'Центральный ФО'
    okato       = Column(String(20))                                           # код ОКАТО
    population  = Column(Integer)                                              # население

    # GIS: граница региона (полигон из GeoJSON)
    geometry    = Column(Geometry(geometry_type='MULTIPOLYGON', srid=4326))
    # Центроид для маркеров на карте
    centroid    = Column(Geometry(geometry_type='POINT', srid=4326))

    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Связи
    accidents       = relationship("Accident",     back_populates="region")
    monthly_stats   = relationship("MonthlyStat",  back_populates="region")

    def __repr__(self):
        return f"<Region {self.code}: {self.name}>"


class Accident(Base):
    """
    Одно ДТП — детальная карточка.
    Используется для точечной карты и глубокой аналитики.
    """
    __tablename__ = "accidents"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    gibdd_id    = Column(String(50), unique=True, index=True)   # ID из системы ГИБДД

    # Место
    region_id   = Column(Integer, ForeignKey("regions.id"), nullable=False, index=True)
    address     = Column(Text)
    road_name   = Column(String(300))                           # название дороги
    km_mark     = Column(Float)                                 # километровая отметка

    # GIS точка ДТП
    location    = Column(Geometry(geometry_type='POINT', srid=4326), index=True)

    # Время
    accident_date   = Column(Date, nullable=False, index=True)
    accident_time   = Column(String(5))                         # 'HH:MM'
    year            = Column(SmallInteger, index=True)
    month           = Column(SmallInteger, index=True)

    # Классификация
    accident_type   = Column(String(100))   # 'Столкновение', 'Наезд на пешехода' и т.д.
    road_condition  = Column(String(100))   # 'Мокрое', 'Сухое', 'Гололёд'
    lighting        = Column(String(50))    # 'Светлое время', 'Тёмное время'
    weather         = Column(String(100))

    # Жертвы
    dead_count      = Column(SmallInteger, default=0, nullable=False)
    hurt_count      = Column(SmallInteger, default=0, nullable=False)
    vehicles_count  = Column(SmallInteger, default=0)
    participants_count = Column(SmallInteger, default=0)

    # Доп. данные в JSON (гибко для расширения)
    extra_data      = Column(JSONB, default={})

    created_at      = Column(DateTime, default=datetime.utcnow)

    # Связи
    region = relationship("Region", back_populates="accidents")

    # Индексы для быстрых выборок
    __table_args__ = (
        Index("ix_accidents_year_month",   "year", "month"),
        Index("ix_accidents_region_date",  "region_id", "accident_date"),
        Index("ix_accidents_location_gist","location", postgresql_using="gist"),
    )

    def __repr__(self):
        return f"<Accident {self.gibdd_id} @ {self.accident_date}>"


class MonthlyStat(Base):
    """
    Агрегированная статистика по регионам за каждый месяц.
    Основная таблица для картограммы — быстрые запросы.
    """
    __tablename__ = "monthly_stats"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    region_id   = Column(Integer, ForeignKey("regions.id"), nullable=False, index=True)
    year        = Column(SmallInteger, nullable=False, index=True)
    month       = Column(SmallInteger, nullable=False, index=True)

    # Основные показатели
    dtp_count   = Column(Integer, default=0, nullable=False)    # количество ДТП
    dead_count  = Column(Integer, default=0, nullable=False)    # погибшие
    hurt_count  = Column(Integer, default=0, nullable=False)    # раненые

    # Производные показатели
    severity_ratio  = Column(Float)     # dead / dtp * 100 — тяжесть ДТП
    per_100k        = Column(Float)     # ДТП на 100 000 населения

    # Источник данных: 'gibdd_api' | 'manual' | 'calculated'
    data_source = Column(String(50), default='gibdd_api')
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Связи
    region = relationship("Region", back_populates="monthly_stats")

    __table_args__ = (
        # Уникальная запись: один регион — один месяц — один год
        Index("uq_monthly_region_period", "region_id", "year", "month", unique=True),
    )

    def __repr__(self):
        return f"<MonthlyStat region={self.region_id} {self.year}/{self.month}>"
