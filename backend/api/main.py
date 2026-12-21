from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.engine.models import BirthData, ChartData
from backend.engine.core import generate_chart
from backend.engine.ephe_adapter import EpheAdapter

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
