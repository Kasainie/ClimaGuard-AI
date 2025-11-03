from fastapi import FastAPI, Query, HTTPException, Depends
from typing import Optional
import datetime
from app.gee_client import get_satellite_data
from app.model import predict_from_records
from app.database import SessionLocal, Region, init_db
from sqlalchemy.orm import Sessionpi 
from app.regions import router as regions_router
from app.forecasts import router as forecasts_router
app = FastAPI(title="ClimaGuard API")
app.include_router(regions_router)
app.include_router(forecasts_router)
try:
    init_db()
except Exception:
    pass
@app.get("/")
def root():
    return {"status": "ClimaGuard API running"}
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@app.get("/api/forecast")
def api_forecast(region_id: Optional[str] = Query(None), lat: Optional[float] = Query(None), lon: Optional[float] = Query(None), days: int = Query(14, ge=3, le=90), db: Session = Depends(get_db)):
    if region_id:
        region = db.query(Region).filter(Region.region_id == region_id).first()
        if not region:
            raise HTTPException(status_code=404, detail=f"Region {region_id} not found")
        try:
            coords_text = db.scalar(region.geom.ST_AsText())
            lon, lat = map(float, coords_text.replace("POINT(", "").replace(")", "").split())
        except Exception:
            raise HTTPException(status_code=500, detail="Invalid geometry format in DB")
    if lat is None or lon is None:
        raise HTTPException(status_code=400, detail="Must provide either region_id or (lat, lon)")
    try:
        records = get_satellite_data({"lat": lat, "lon": lon, "radius_km": 10}, days=days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Satellite data error: {e}")
    result = predict_from_records(records)
    meta = {"region_id": region_id or f"coords-{lat:.4f}-{lon:.4f}", "lat": lat, "lon": lon, "run_time": datetime.datetime.utcnow().isoformat() + "Z", "model_version": "v1"}
    return {"meta": meta, "forecast": result}
