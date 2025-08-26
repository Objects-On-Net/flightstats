import os
import requests
from typing import Optional, Dict, Any
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# ---- Config ----
load_dotenv()
ACCESS_KEY = os.getenv("ACCESS_KEY")  # put ACCESS_KEY=... in .env
BASE_URL = "http://api.aviationstack.com/v1/flights"  # Aviationstack endpoint

app = FastAPI(title="Aviationstack Proxy", version="1.0.0")

# (Optional) enable CORS for local testing; restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change to your frontend origin(s)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health() -> Dict[str, Any]:
    return {"ok": True}

@app.get("/flights")
def get_flights(
    airline_iata: Optional[str] = Query(None, description="Airline IATA (e.g., AA, DL, UA)"),
    flight_status: Optional[str] = Query(None, description="active|scheduled|landed|cancelled|incident|diverted"),
    dep_iata: Optional[str] = Query(None, description="Departure airport IATA (e.g., JFK)"),
    arr_iata: Optional[str] = Query(None, description="Arrival airport IATA (e.g., LAX)"),
    flight_number: Optional[str] = Query(None, description="Flight number (e.g., 100)"),
    limit: int = Query(25, ge=1, le=1000, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
):
    """
    Proxy to Aviationstack /v1/flights. Any provided filters are forwarded.
    """
    if not ACCESS_KEY:
        raise HTTPException(status_code=500, detail="ACCESS_KEY missing. Add it to your .env")

    params: Dict[str, Any] = {
        "access_key": ACCESS_KEY,
        "limit": limit,
        "offset": offset,
    }
    # forward optional filters if provided
    if airline_iata:
        params["airline_iata"] = airline_iata
    if flight_status:
        params["flight_status"] = flight_status
    if dep_iata:
        params["dep_iata"] = dep_iata
    if arr_iata:
        params["arr_iata"] = arr_iata
    if flight_number:
        params["flight_number"] = flight_number

    try:
        r = requests.get(BASE_URL, params=params, timeout=30)
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Upstream network error: {e}")

    # Pass through errors from Aviationstack
    if r.status_code != 200:
        raise HTTPException(status_code=r.status_code, detail=r.text)

    try:
        return r.json()
    except ValueError:
        # Not JSON? Return raw text
        return {"raw": r.text}

# --- Optional: keep your original CLI function for quick local testing ---
def main_cli():
    if not ACCESS_KEY:
        raise ValueError("Missing ACCESS_KEY in environment (.env file).")
    params = {"access_key": ACCESS_KEY}
    r = requests.get(BASE_URL, params=params, timeout=20)
    print(r.status_code, r.text[:300])

if __name__ == "__main__":
    # Optional: run the CLI test when you execute `python app.py`
    main_cli()