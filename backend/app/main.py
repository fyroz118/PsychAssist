from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Any
from .epidemiology import validate_records, summarize

app = FastAPI(title="PsychAssist API", version="0.1.0")

class DatasetRequest(BaseModel):
    records: list[dict[str, Any]]
    suppression_threshold: int = Field(default=5, ge=2, le=100)

@app.get("/health")
def health():
    return {"status": "ok", "service": "PsychAssist API"}

@app.post("/v1/epidemiology/validate")
def validate(payload: DatasetRequest):
    return validate_records(payload.records)

@app.post("/v1/epidemiology/summary")
def epidemiology_summary(payload: DatasetRequest):
    try:
        return summarize(payload.records, payload.suppression_threshold)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
