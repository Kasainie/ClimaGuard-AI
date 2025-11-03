from sqlalchemy import create_engine, Column, String, Integer, DateTime, Float, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from geoalchemy2 import Geometry
import datetime
from app.config import DATABASE_URL
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
class Region(Base):
    __tablename__ = "regions"
    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(String, unique=True, index=True)
    name = Column(String)
    geom = Column(Geometry("POINT", srid=4326))
class Forecast(Base):
    __tablename__ = "forecasts"
    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(String, ForeignKey("regions.region_id"))
    generated_at = Column(DateTime, default=datetime.datetime.utcnow)
    risk_level = Column(String)
    avg_risk = Column(Float)
    data = Column(JSON)
def init_db():
    Base.metadata.create_all(bind=engine)
