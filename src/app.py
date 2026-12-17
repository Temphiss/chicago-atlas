"""FastAPI backend for Chicago Atlas real-time safety alerts & route navigation."""

from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from src.database import init_db
from src import alert_service

app = FastAPI(
    title="Chicago Atlas API",
    description="Real-time Chicago city navigation and spatial safety alert backend (DemonHacks 26 Finalist).",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    init_db()


class AlertCreate(BaseModel):
    title: str
    category: str = Field(..., examples=["Safety", "Transit", "Traffic", "Weather"])
    severity: int = Field(..., ge=1, le=5)
    description: str
    neighborhood: str
    latitude: float
    longitude: float
    radius_meters: int = 400


class Waypoint(BaseModel):
    lat: float
    lon: float


class RouteRequest(BaseModel):
    waypoints: List[Waypoint]
    buffer_km: float = 0.6


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "chicago-atlas"}


@app.get("/locations")
def get_locations(neighborhood: Optional[str] = None):
    return {"locations": alert_service.list_locations(neighborhood)}


@app.get("/alerts/nearby")
def nearby_alerts(
    lat: float = Query(..., description="User latitude (e.g., 41.8781)"),
    lon: float = Query(..., description="User longitude (e.g., -87.6298)"),
    radius_km: float = Query(2.0, gt=0, le=25.0),
    min_severity: int = Query(1, ge=1, le=5),
):
    alerts = alert_service.get_nearby_alerts(lat, lon, radius_km=radius_km, min_severity=min_severity)
    return {"count": len(alerts), "alerts": alerts}


@app.post("/alerts", status_code=201)
def post_alert(payload: AlertCreate):
    return alert_service.create_alert(**payload.model_dump())


@app.patch("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int):
    updated = alert_service.resolve_alert(alert_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Alert not found")
    return updated


@app.post("/routes/evaluate")
def evaluate_route(payload: RouteRequest):
    pts = [w.model_dump() for w in payload.waypoints]
    return alert_service.evaluate_route(pts, buffer_km=payload.buffer_km)
