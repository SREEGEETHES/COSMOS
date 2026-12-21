from fastapi import FastAPI

app = FastAPI(title="Jyotish Cosmos API")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Jyotish Cosmos API is running"}
