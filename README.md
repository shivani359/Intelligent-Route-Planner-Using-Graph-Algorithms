# Intelligent Route Planner

Route planning on a synthetic 5x5 city grid using Dijkstra and A*.

## Features
- Fastest, shortest, fewest-toll, eco (simple proxy) and weighted objectives
- Turn penalties, traffic multipliers and road closures
- Pareto-optimal alternative routes
- Turn-by-turn directions
- FastAPI backend, React + Leaflet frontend, pytest tests

## Run the backend
    cd backend
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    pytest
    uvicorn app:app --reload       # API docs: http://localhost:8000/docs

## Run the frontend (second terminal)
    cd frontend
    npm install
    npm run dev                    # http://localhost:5173

## Standalone demo
`docs/index.html` is a separate JavaScript version that opens in any browser. It also has a rush-hour preset and an A* search animation.

## Limitations
Made-up road data, simulated times, no live traffic or OpenStreetMap import.
