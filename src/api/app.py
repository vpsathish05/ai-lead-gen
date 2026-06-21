from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from src.core.config import settings
from src.core.logging import configure_logging
from src.api.routes.leads import router as leads_router

configure_logging()
app = FastAPI(title="AI Lead Gen", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads_router, prefix="/api")

@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.ENV}

@app.post("/api/pipeline/run", status_code=202)
def trigger_pipeline() -> dict:
    from src.worker import run_pipeline_task
    run_pipeline_task.delay()
    return {"status": "queued"}

# Serve React build in production
_static = os.path.join(os.path.dirname(__file__), "../../dashboard/dist")
if os.path.exists(_static):
    app.mount("/", StaticFiles(directory=_static, html=True), name="static")
