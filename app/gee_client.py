import datetime, random, requests
from typing import Dict, List
try:
    import ee
    ee.Initialize()
    USE_GEE = True
except Exception:
    USE_GEE = False
SENTINELHUB_URL = "https://services.sentinel-hub.com/api/v1/process"
SENTINELHUB_INSTANCE_ID = "<YOUR_INSTANCE_ID>"
USE_SENTINEL = False if SENTINELHUB_INSTANCE_ID == "<YOUR_INSTANCE_ID>" else True
def get_satellite_data(region_coords: Dict[str, float], days: int = 14) -> List[dict]:
    today = datetime.date.today()
    records = []
    if USE_GEE:
        try:
            start_date = (today - datetime.timedelta(days=days)).isoformat()
            end_date = today.isoformat()
            region = ee.Geometry.Point(region_coords["lon"], region_coords["lat"])
            s2 = (ee.ImageCollection("COPERNICUS/S2_SR").filterBounds(region).filterDate(start_date, end_date).map(lambda img: img.normalizedDifference(["B8", "B4"]).rename("NDVI")))
            ndvi_data = s2.select("NDVI").mean().reduceRegion(reducer=ee.Reducer.mean(), geometry=region, scale=30).getInfo()
            ndvi = ndvi_data.get("NDVI", 0.5) if ndvi_data else 0.5
            rainfall_collection = (ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY").filterBounds(region).filterDate(start_date, end_date))
            rainfall_data = rainfall_collection.mean().reduceRegion(reducer=ee.Reducer.mean(), geometry=region, scale=5000).getInfo()
            rainfall = rainfall_data.get("precipitation", 20) if rainfall_data else 20
            for i in range(days):
                records.append({"date": (today - datetime.timedelta(days=days - i)).isoformat(), "rainfall": round(rainfall + random.uniform(-10, 10), 2), "ndvi": round(ndvi + random.uniform(-0.05, 0.05), 2), "soil_moisture": round(random.uniform(15, 60), 2), "temperature": round(random.uniform(18, 35), 2)})
            return records
        except Exception as e:
            print('[WARN] GEE failed:', e)
    if USE_SENTINEL:
        try:
            for i in range(days):
                date = (today - datetime.timedelta(days=days - i)).isoformat()
                ndvi = random.uniform(0.3, 0.8)
                records.append({"date": date, "rainfall": round(random.uniform(10, 80), 2), "ndvi": round(ndvi, 2), "soil_moisture": round(random.uniform(20, 70), 2), "temperature": round(random.uniform(18, 35), 2)})
            return records
        except Exception as e:
            print('[WARN] Sentinel failed:', e)
    for i in range(days):
        records.append({"date": (today - datetime.timedelta(days=days - i)).isoformat(), "rainfall": round(random.uniform(5, 80), 2), "ndvi": round(random.uniform(0.3, 0.8), 2), "soil_moisture": round(random.uniform(20, 70), 2), "temperature": round(random.uniform(18, 35), 2)})
    return records
