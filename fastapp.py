import os
import requests
import json
from typing import Optional, Dict, Any
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# ---- Load ACCESS_KEY from .env ----
load_dotenv()
ACCESS_KEY = os.getenv("ACCESS_KEY")

BASE_URL = "http://api.aviationstack.com/v1/flights"

# ---- Create FastAPI app ----
app = FastAPI(title="Aviationstack FastAPI Wrapper", version="1.0.0")

# ---- Enable CORS ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Root endpoint ----
@app.get("/")
def root():
    print("🏠 Root endpoint called")
    return {"message": "FastAPI is running. See /docs for API, /flights for data."}

# ---- Health check ----
@app.get("/health")
def health() -> Dict[str, Any]:
    print("✅ /health endpoint was called")
    return {"ok": True}

# ---- Flights endpoint ----
@app.get("/flights")
def get_flights(
    airline_iata: Optional[str] = Query(None, description="Airline IATA code (e.g., AA, DL, UA)"),
    flight_status: Optional[str] = Query(None, description="active|scheduled|landed|cancelled"),
    dep_iata: Optional[str] = Query(None, description="Departure airport IATA code"),
    arr_iata: Optional[str] = Query(None, description="Arrival airport IATA code"),
    flight_number: Optional[str] = Query(None, description="Flight number (e.g., 100)"),
    limit: int = Query(25, ge=1, le=1000, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
):
    print(f"✈️ /flights called with airline={airline_iata}, status={flight_status}, dep={dep_iata}, arr={arr_iata}")

    if not ACCESS_KEY:
        raise HTTPException(status_code=500, detail="ACCESS_KEY missing. Add it to your .env file")

    # Build request params
    params = {"access_key": ACCESS_KEY, "limit": limit, "offset": offset}
    if airline_iata: params["airline_iata"] = airline_iata
    if flight_status: params["flight_status"] = flight_status
    if dep_iata: params["dep_iata"] = dep_iata
    if arr_iata: params["arr_iata"] = arr_iata
    if flight_number: params["flight_number"] = flight_number

    print("👉 Sending request to Aviationstack with params:", params)

    # Send request
    try:
        r = requests.get(BASE_URL, params=params, timeout=30)
    except requests.RequestException as e:
        print("❌ Network error:", e)
        raise HTTPException(status_code=502, detail=f"Upstream network error: {e}")

    print(f"✅ Aviationstack responded with status {r.status_code}")

    # Parse response
    try:
        data = r.json()
        # Pretty-print JSON in terminal
        print("📡 API response:\n", json.dumps(data, indent=2))
        return data
    except ValueError:
        print("📡 API raw text:\n", r.text)
        return {"raw": r.text}






