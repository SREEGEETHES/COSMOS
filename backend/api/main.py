from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from backend.engine.models import BirthData, ChartData, PlanetName
from backend.engine.core import generate_chart
from backend.engine.dasha import calculate_vimshottari, DashaPeriod

app = FastAPI(title="Jyotish Cosmos API")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Jyotish Cosmos API is running"}

@app.post("/api/chart", response_model=ChartData)
def get_chart(birth_data: BirthData):
    try:
        chart = generate_chart(birth_data)
        return chart
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class DashaResponse(BaseModel):
    periods: List[DashaPeriod]

@app.post("/api/dasha", response_model=DashaResponse)
def get_dasha(birth_data: BirthData):
    try:
        chart = generate_chart(birth_data)
        moon_pos = chart.planets[PlanetName.MOON]
        
        moon_nak_lord = moon_pos.nakshatra.lord
        moon_degree_in_nak = moon_pos.nakshatra.degree_in_nakshatra
        
        periods = calculate_vimshottari(moon_nak_lord, moon_degree_in_nak, chart.julian_day_ut)
        return DashaResponse(periods=periods)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
