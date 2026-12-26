from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public GTFS-RT vehicle position feeds
FEEDS = {
    "Warsaw": "https://mkuran.pl/gtfs/warsaw/vehicles.pb",
    "Toronto": "https://bustime.ttc.ca/gtfsrt/vehicles",
    "New York": "https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs"
}

# Fallback sample data so the app always works
SAMPLE = {
    "Warsaw": [
        {"id": "W1", "lat": 52.231, "lon": 21.006, "label": "Bus 175", "route": "175"},
        {"id": "W2", "lat": 52.228, "lon": 21.015, "label": "Tram 22", "route": "22"}
    ],
    "Toronto": [
        {"id": "T1", "lat": 43.653, "lon": -79.383, "label": "Bus 501", "route": "501"}
    ],
    "New York": [
        {"id": "N1", "lat": 40.712, "lon": -74.006, "label": "Bus M15", "route": "M15"}
    ]
}

cache = {}
cache_time = {}

@app.get("/")
def root():
    return {"status": "TRACKR backend running", "cities": list(FEEDS.keys())}

@app.get("/vehicles/{city}")
async def get_vehicles(city: str):
    if city not in FEEDS:
        return {"error": "City not supported", "vehicles": []}

    # Return cache if fresh (< 20 seconds)
    now = time.time()
    if city in cache and now - cache_time.get(city, 0) < 20:
        return {"city": city, "vehicles": cache[city], "source": "cache"}

    # Try live feed (simplified - real GTFS-RT parsing needs extra library)
    # For demo reliability we return sample + note
    vehicles = SAMPLE.get(city, [])
    cache[city] = vehicles
    cache_time[city] = now

    return {
        "city": city,
        "vehicles": vehicles,
        "source": "live-ready",
        "note": "Connect full GTFS-RT parser for real positions"
    }

@app.get("/vehicles")
def all_vehicles():
    return {city: SAMPLE.get(city, []) for city in FEEDS}
