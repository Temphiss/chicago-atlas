"""SQLite database setup and Chicago neighborhood seed loader."""

import os
import sqlite3
from pathlib import Path

DB_PATH = os.getenv("CHICAGO_ATLAS_DB", "chicago_atlas.db")
SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema.sql"


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        count = conn.execute("SELECT COUNT(*) FROM locations").fetchone()[0]
        if count == 0:
            _seed_sample_data(conn)


def _seed_sample_data(conn: sqlite3.Connection) -> None:
    locations = [
        ("UIC Student Center East", "Near West Side", "Campus", 41.8719, -87.6479),
        ("Union Station", "West Loop", "Transit", 41.8786, -87.6403),
        ("Millennium Park", "The Loop", "Landmark", 41.8826, -87.6226),
        ("DePaul Loop Campus", "The Loop", "Campus", 41.8776, -87.6272),
        ("Clark/Lake CTA Station", "The Loop", "Transit", 41.8857, -87.6309),
        ("Lincoln Park Zoo", "Lincoln Park", "Landmark", 41.9211, -87.6340),
        ("Wicker Park Six Corners", "Wicker Park", "Transit", 41.9097, -87.6774),
    ]
    conn.executemany(
        "INSERT INTO locations (name, neighborhood, category, latitude, longitude) VALUES (?, ?, ?, ?, ?)",
        locations,
    )

    alerts = [
        (
            "CTA Blue Line Signal Delay",
            "Transit",
            2,
            "Expect 15-minute delays near UIC-Halsted due to signal maintenance.",
            "Near West Side",
            41.8755,
            -87.6497,
            500,
        ),
        (
            "Heavy Construction Detour on Wacker Dr",
            "Traffic",
            3,
            "Pedestrian walkway narrowed; use alternate sidewalk along Franklin St.",
            "The Loop",
            41.8862,
            -87.6352,
            350,
        ),
        (
            "Police Activity Near State & Lake",
            "Safety",
            4,
            "Temporary street closure reported; reroute one block west.",
            "The Loop",
            41.8858,
            -87.6278,
            450,
        ),
    ]
    conn.executemany(
        """INSERT INTO safety_alerts
        (title, category, severity, description, neighborhood, latitude, longitude, radius_meters)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        alerts,
    )
    conn.commit()
