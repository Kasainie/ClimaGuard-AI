from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import SessionLocal, Forecast, Region
router = APIRouter(prefix="/api/latest-forecasts", tags=["forecasts"])
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@router.get("/")
def latest_forecasts(db: Session = Depends(get_db)):
    subquery = (db.query(Forecast.region_id, func.max(Forecast.generated_at).label("latest_time")).group_by(Forecast.region_id).subquery())
    results = (db.query(Forecast, Region.name, Region.geom.ST_AsText().label("geom_wkt")).join(subquery, (Forecast.region_id == subquery.c.region_id) & (Forecast.generated_at == subquery.c.latest_time)).join(Region, Region.region_id == Forecast.region_id).all())
    output = []
    for forecast, region_name, geom_wkt in results:
        lon, lat = map(float, geom_wkt.replace("POINT(", "").replace(")", "").split())
        output.append({"region_id": forecast.region_id, "region_name": region_name, "lat": lat, "lon": lon, "risk_level": forecast.risk_level, "avg_risk": forecast.avg_risk, "generated_at": forecast.generated_at.isoformat(), "data": forecast.data})
    return {"count": len(output), "forecasts": output}
