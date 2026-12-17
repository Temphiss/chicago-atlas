# Chicago Atlas (DemonHacks 26 Finalist)

City-navigation and real-time safety alert backend built in Python and SQL for DemonHacks 26 (selected 1 of 250 applicants; Top 10 of 35 teams).

## Features
- **SQL Spatial Location & Alert Store**: Normalized SQLite schema storing Chicago neighborhoods, transit hubs, real-time safety incidents, and user alert subscriptions.
- **Proximity & Corridor Queries**: Fast bounding-box SQL pre-filtering combined with Haversine distance calculation to find active alerts within any radius.
- **Route Safety Evaluator**: Scores multi-waypoint walking/transit routes across Chicago and flags nearby active incidents in real time.
- **FastAPI REST API**: Interactive OpenAPI docs (`/docs`) for mobile/web frontends to query alerts, submit new incidents, and evaluate routes.

## Project Structure
```
chicago-atlas/
├── main.py                # Uvicorn launcher
├── schema.sql             # SQL tables & indexes
├── src/
│   ├── database.py        # SQLite connection, schema init & Chicago seed data
│   ├── geo_utils.py       # Haversine math & bounding-box helpers
│   ├── alert_service.py   # SQL queries for nearby alerts & route scoring
│   └── app.py             # FastAPI REST endpoints
└── requirements.txt
```

## Quick Start
```bash
pip install -r requirements.txt
python main.py
# Open interactive API docs at http://127.0.0.1:8000/docs
```

## Team & credits
Chicago Atlas was built at **DemonHacks 26** by a team of 4 in a 24-hour sprint, and finished as a top-10 finalist out of 35 teams. I built the Python and SQL backend. This repo is my cleaned-up version of that backend, with sample Chicago data.

## Tests
Run `pytest` (they also run on GitHub Actions on every push).

## License
MIT © Abdulmoiz Arfan
