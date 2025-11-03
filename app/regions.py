from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import SessionLocal, Region
router = APIRouter(prefix="/api/regions", tags=["regions"])
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@router.get("/", response_model=List[dict])
def list_regions(db: Session = Depends(get_db)):
    regions = db.query(Region).all()
    result = []
    for r in regions:
        coords = None
        try:
            coords = db.scalar(r.geom.ST_AsText())
        except Exception:
            pass
        result.append({"region_id": r.region_id, "name": r.name, "geometry": coords})
    return result
@router.get("/{region_id}")
def get_region(region_id: str, db: Session = Depends(get_db)):
    region = db.query(Region).filter(Region.region_id == region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")
    coords = db.scalar(region.geom.ST_AsText())
    return {"region_id": region.region_id, "name": region.name, "geometry": coords}
