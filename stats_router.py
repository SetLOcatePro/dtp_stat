from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.core.database import get_db
from app.models.models import MonthlyStat, Region

router = APIRouter()

MONTH_NAMES = {
    1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
    5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
    9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
}

@router.get("/yearly", summary="Помесячная статистика за год")
async def get_yearly_stats(
    region: str = Query("877", description="Код региона"),
    year: int = Query(2026, description="Год"),
    db: AsyncSession = Depends(get_db)
):
    region_q = await db.execute(select(Region).where(Region.code == region))
    reg = region_q.scalar_one_or_none()
    if not reg:
        return {"error": "Регион не найден"}

    stats_q = await db.execute(
        select(MonthlyStat)
        .where(and_(MonthlyStat.region_id == reg.id, MonthlyStat.year == year))
        .order_by(MonthlyStat.month)
    )
    stats = stats_q.scalars().all()

    data = [
        {
            "month": s.month,
            "month_name": MONTH_NAMES.get(s.month, str(s.month)),
            "dtp": s.dtp_count,
            "dead": s.dead_count,
            "hurt": s.hurt_count,
        }
        for s in stats
    ]

    return {
        "region": reg.name,
        "year": year,
        "data": data,
        "totals": {
            "dtp": sum(d["dtp"] for d in data),
            "dead": sum(d["dead"] for d in data),
            "hurt": sum(d["hurt"] for d in data),
        }
    }

@router.get("/summary", summary="Сводка по России")
async def get_summary(
    year: int = Query(2026),
    month: int = Query(4),
):
    return {"year": year, "month": month, "note": "Доступно после заполнения БД"}