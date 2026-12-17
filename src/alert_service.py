"""SQL-backed query service for real-time Chicago safety alerts and route scoring."""

from datetime import datetime, timezone
from typing import Dict, List, Optional
from src.database import get_connection
from src.geo_utils import bounding_box, haversine_km


def get_nearby_alerts(lat: float, lon: float, radius_km: float = 2.0, min_severity: int = 1) -> List[Dict]:
    """Query active alerts within radius_km using SQL bounding-box + Haversine refinement."""
    min_lat, max_lat, min_lon, max_lon = bounding_box(lat, lon, radius_km)
    query = """
        SELECT * FROM safety_alerts
        WHERE is_active = 1
          AND severity >= ?
          AND latitude BETWEEN ? AND ?
          AND longitude BETWEEN ? AND ?
        ORDER BY severity DESC, reported_at DESC
    """
    with get_connection() as conn:
        rows = conn.execute(query, (min_severity, min_lat, max_lat, min_lon, max_lon)).fetchall()

    results = []
    for row in rows:
        dist = haversine_km(lat, lon, row["latitude"], row["longitude"])
        if dist <= radius_km:
            item = dict(row)
            item["distance_km"] = round(dist, 3)
            results.append(item)

    results.sort(key=lambda x: (-x["severity"], x["distance_km"]))
    return results


def create_alert(
    title: str,
    category: str,
    severity: int,
    description: str,
    neighborhood: str,
    latitude: float,
    longitude: float,
    radius_meters: int = 400,
) -> Dict:
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO safety_alerts
            (title, category, severity, description, neighborhood, latitude, longitude, radius_meters)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (title, category, severity, description, neighborhood, latitude, longitude, radius_meters),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM safety_alerts WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return dict(row)


def resolve_alert(alert_id: int) -> Optional[Dict]:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            "UPDATE safety_alerts SET is_active = 0, resolved_at = ? WHERE id = ?",
            (now, alert_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM safety_alerts WHERE id = ?", (alert_id,)).fetchone()
        return dict(row) if row else None


def evaluate_route(waypoints: List[Dict[str, float]], buffer_km: float = 0.6) -> Dict:
    """Evaluate a list of {lat, lon} waypoints and compute an overall safety score (0-100)."""
    flagged = {}
    for pt in waypoints:
        nearby = get_nearby_alerts(pt["lat"], pt["lon"], radius_km=buffer_km)
        for alert in nearby:
            flagged[alert["id"]] = alert

    alerts_list = list(flagged.values())
    penalty = sum(a["severity"] * 8 for a in alerts_list)
    safety_score = max(0, 100 - penalty)
    risk_level = "LOW" if safety_score >= 80 else ("MODERATE" if safety_score >= 50 else "HIGH")

    return {
        "safety_score": safety_score,
        "risk_level": risk_level,
        "alerts_along_route": alerts_list,
    }


def list_locations(neighborhood: Optional[str] = None) -> List[Dict]:
    with get_connection() as conn:
        if neighborhood:
            rows = conn.execute(
                "SELECT * FROM locations WHERE LOWER(neighborhood) = LOWER(?)", (neighborhood,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM locations ORDER BY neighborhood, name").fetchall()
        return [dict(r) for r in rows]
