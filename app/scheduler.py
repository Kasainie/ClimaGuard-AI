import datetime, logging
from apscheduler.schedulers.background import BackgroundScheduler
from app.database import SessionLocal, Region, Forecast
from app.gee_client import get_satellite_data
from app.model import predict_from_records
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("scheduler")
def run_daily_forecast_job():
    db = SessionLocal()
    try:
        regions = db.query(Region).all()
        logger.info(f"Starting daily forecast for {len(regions)} regions")
        for region in regions:
            coords_text = db.scalar(region.geom.ST_AsText())
            lon, lat = map(float, coords_text.replace("POINT(", "").replace(")", "").split())
            records = get_satellite_data({"lat": lat, "lon": lon, "radius_km": 10}, days=14)
            result = predict_from_records(records)
            f = Forecast(region_id=region.region_id, generated_at=datetime.datetime.utcnow(), risk_level=result.get("severity"), avg_risk=result.get("avg_risk"), data=result)
            db.add(f)
            db.commit()
            logger.info(f"Forecast updated for {region.name} ({region.region_id})")
    except Exception as e:
        logger.error(f"Scheduler error: {e}")
    finally:
        db.close()
def start_scheduler():
    scheduler = BackgroundScheduler(timezone="UTC")
    scheduler.add_job(run_daily_forecast_job, "cron", hour=0, minute=0)
    scheduler.start()
    logger.info("ClimaGuard Scheduler started (daily at 00:00 UTC)")
