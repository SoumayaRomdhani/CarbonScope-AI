from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.inference import (
    estimate_from_payload,
    forecast_next_months,
    generate_summary,
    get_anomalies,
    get_hotspots,
    get_overview,
    predict_category,
)

app = FastAPI(title='CarbonScope AI API', version='1.0.0')


class TransactionPayload(BaseModel):
    supplier_name: str = Field(default='')
    description: str = Field(default='')
    department: str = Field(default='')
    country: str = Field(default='')
    unit: str = Field(default='')
    amount_usd: float = Field(default=0.0)


class EmissionPayload(BaseModel):
    category: str
    quantity: float
    supplier_name: str = Field(default='')
    description: str = Field(default='')


@app.get('/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/overview')
def overview() -> dict:
    return get_overview()


@app.get('/hotspots')
def hotspots(limit: int = 10) -> list[dict]:
    return get_hotspots(limit=limit)


@app.get('/anomalies')
def anomalies(limit: int = 15) -> list[dict]:
    return get_anomalies(limit=limit)


@app.get('/forecast')
def forecast(periods: int = 3) -> list[dict]:
    return forecast_next_months(periods=periods)


@app.get('/summary')
def summary() -> dict[str, str]:
    return {'summary': generate_summary()}


@app.post('/classify_transaction')
def classify_transaction(payload: TransactionPayload) -> dict:
    return predict_category(payload.model_dump())


@app.post('/estimate_emissions')
def estimate_emissions(payload: EmissionPayload) -> dict:
    return estimate_from_payload(payload.model_dump())
