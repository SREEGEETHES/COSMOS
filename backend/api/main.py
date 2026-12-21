from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from backend.engine.models import BirthData, ChartData, PlanetName
from backend.engine.core import generate_chart
from backend.engine.dasha import calculate_vimshottari, DashaPeriod
from backend.engine.astrology import check_aspect, calculate_aspect_orb, get_chara_karakas
from backend.engine.roles import get_functional_roles
from backend.engine.timing import compute_timing_score, get_period_color
from backend.engine.transit import get_transit_positions, check_sade_sati
from backend.engine.prasna import evaluate_prasna

app = FastAPI(title="Jyotish Cosmos API")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Jyotish Cosmos API is running"}

@app.get("/api/places")
def get_places(q: str):
    import geonamescache
    gc = geonamescache.GeonamesCache()
    cities = gc.get_cities()
    results = []
    q_lower = q.lower()
    for c in cities.values():
        if c['name'].lower().startswith(q_lower):
            results.append({
                "name": c['name'],
                "countrycode": c['countrycode'],
                "latitude": c['latitude'],
                "longitude": c['longitude'],
                "timezone": c['timezone']
            })
            if len(results) >= 10:
                break
    return results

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
        
        for p1 in chart.planets.values():
            for p2 in chart.planets.values():
                if p1.name == p2.name: continue
                if check_aspect(p1, p2.rasi_num):
                    dist = (p2.rasi_num - p1.rasi_num + 1)
                    if dist <= 0: dist += 12
                    orb = calculate_aspect_orb(p1.norm_degree, p2.norm_degree, dist)
                    aspects_list.append(AspectItem(
                        aspecting_planet=p1.name,
                        aspected_rasi=p2.rasi_num,
                        aspected_planet=p2.name,
                        orb=orb
                    ))
                    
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

class PrasnaRequest(BaseModel):
    query_data: BirthData
    question_house: int
    
class PrasnaResponse(BaseModel):
    outcome: str
    reasons: List[str]
    lagna_lord: str
    karya_lord: str

class TimingRequest(BaseModel):
    query_data: BirthData
    md_lord: PlanetName
    ad_lord: PlanetName

class TimingResponse(BaseModel):
    score: int
    color: str

@app.post("/api/timing", response_model=TimingResponse)
def get_timing(req: TimingRequest):
    try:
        chart = generate_chart(req.query_data)
        lagna_num = chart.ascendant.rasi_num
        roles = get_functional_roles(lagna_num)
        
        md_planet = chart.planets[req.md_lord]
        ad_planet = chart.planets[req.ad_lord]
        
        md_lord_roles = []
        ad_lord_roles = []
        if req.md_lord in roles["Yogakarakas"]: md_lord_roles.append("Yogakaraka")
        if req.ad_lord in roles["Yogakarakas"]: ad_lord_roles.append("Yogakaraka")
        if req.md_lord in roles["Marakas"]: md_lord_roles.append("Maraka")
        if req.ad_lord in roles["Marakas"]: ad_lord_roles.append("Maraka")
        if req.md_lord == roles["Badhakesh"]: md_lord_roles.append("Badhaka")
        if req.ad_lord == roles["Badhakesh"]: ad_lord_roles.append("Badhaka")
        
        def get_house(p_rasi, l_rasi):
            d = p_rasi - l_rasi + 1
            return d if d > 0 else d + 12
            
        score = compute_timing_score(
            md_lord=req.md_lord,
            ad_lord=req.ad_lord,
            md_lord_roles=md_lord_roles,
            ad_lord_roles=ad_lord_roles,
            md_lord_dignity=md_planet.dignity,
            ad_lord_dignity=ad_planet.dignity,
            md_lord_house=get_house(md_planet.rasi_num, lagna_num),
            ad_lord_house=get_house(ad_planet.rasi_num, lagna_num),
            md_ad_relationship="Neutral"
        )
        return TimingResponse(score=score, color=get_period_color(score))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/prasna", response_model=PrasnaResponse)
def api_evaluate_prasna(req: PrasnaRequest):
    try:
        chart = generate_chart(req.query_data)
        result = evaluate_prasna(chart, req.question_house)
        return PrasnaResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

from backend.report.html_builder import build_html_report
from backend.report.pdf_generator import generate_pdf
import tempfile
from fastapi.responses import FileResponse
import os
from backend.engine.narrative import RuleEngine

class ReportRequest(BaseModel):
    query_data: BirthData
    lang: str = "en"

@app.post("/api/report/pdf")
def api_generate_report(req: ReportRequest):
    try:
        chart = generate_chart(req.query_data)
        html = build_html_report(chart, req.lang)
        
        fd, temp_path = tempfile.mkstemp(suffix=".pdf")
        os.close(fd)
        
        # Provide text content for ReportLab fallback with all 11 sections
        sections_text = [
            "Jyotish Cosmos Report",
            "1. User details: " + str(chart.julian_day_ut),
            "2. Charts",
            "3. Prasna",
            "4. Planet Positions",
            "5. Dasha-Bhukti",
            "6. 7 Chara Karakas",
            "7. Sthira Karakas",
            "8. Functional roles",
            "9. Bhava Karakas",
            "10. Karmic & Subconscious drivers",
            "11. Life-area forecasts",
            "\nNarratives:"
        ]
        
        narrative_texts = [n["text"] for n in RuleEngine().get_narrative(chart, req.lang)]
        text_content = "\n".join(sections_text + narrative_texts)
        
        generate_pdf(html, text_content, temp_path)
        
        return FileResponse(temp_path, media_type="application/pdf", filename="Jyotish_Cosmos_Report.pdf")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


