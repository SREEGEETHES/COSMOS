from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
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

from backend.engine.astrology import check_aspect, calculate_aspect_orb, get_chara_karakas
from backend.engine.roles import get_functional_roles

class RoleResponse(BaseModel):
    yogakarakas: List[PlanetName]
    marakas: List[PlanetName]
    badhaka_house: int
    badhakesh: PlanetName
    chara_karakas: dict

@app.post("/api/roles", response_model=RoleResponse)
def get_roles(birth_data: BirthData):
    try:
        chart = generate_chart(birth_data)
        lagna_num = chart.ascendant.rasi_num
        roles = get_functional_roles(lagna_num)
        chara = get_chara_karakas(chart.planets)
        
        return RoleResponse(
            yogakarakas=roles["Yogakarakas"],
            marakas=roles["Marakas"],
            badhaka_house=roles["BadhakaHouse"],
            badhakesh=roles["Badhakesh"],
            chara_karakas=chara
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class AspectItem(BaseModel):
    aspecting_planet: PlanetName
    aspected_rasi: int
    aspected_planet: Optional[PlanetName] = None
    orb: float

class AspectsResponse(BaseModel):
    aspects: List[AspectItem]

@app.post("/api/aspects", response_model=AspectsResponse)
def get_aspects(birth_data: BirthData):
    try:
        chart = generate_chart(birth_data)
        aspects_list = []
        
        # Check all planet-to-planet and planet-to-house aspects
        for p1 in chart.planets.values():
            for p2 in chart.planets.values():
                if p1.name == p2.name: continue
                if check_aspect(p1, p2.rasi_num):
                    # Aspecting house
                    dist = (p2.rasi_num - p1.rasi_num + 1)
                    if dist <= 0: dist += 12
                    orb = calculate_aspect_orb(p1.norm_degree, p2.norm_degree, dist)
                    aspects_list.append(AspectItem(
                        aspecting_planet=p1.name,
                        aspected_rasi=p2.rasi_num,
                        aspected_planet=p2.name,
                        orb=orb
                    ))
                    
            # Check aspect to lagna
            if check_aspect(p1, chart.ascendant.rasi_num):
                dist = (chart.ascendant.rasi_num - p1.rasi_num + 1)
                if dist <= 0: dist += 12
                orb = calculate_aspect_orb(p1.norm_degree, chart.ascendant.norm_degree, dist)
                aspects_list.append(AspectItem(
                    aspecting_planet=p1.name,
                    aspected_rasi=chart.ascendant.rasi_num,
                    aspected_planet=PlanetName.ASCENDANT,
                    orb=orb
                ))
                
        return AspectsResponse(aspects=aspects_list)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

def get_roles(birth_data: BirthData):
    try:
        chart = generate_chart(birth_data)
        lagna_num = chart.ascendant.rasi_num
        roles = get_functional_roles(lagna_num)
        chara = get_chara_karakas(chart.planets)
        
        return RoleResponse(
            yogakarakas=roles["Yogakarakas"],
            marakas=roles["Marakas"],
            badhaka_house=roles["BadhakaHouse"],
            badhakesh=roles["Badhakesh"],
            chara_karakas=chara
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

