import os
import json
import requests
from datetime import datetime

API_URL = "https://api.open-meteo.com/v1/forecast"

# Our global targets
CITIES = {
    "Nairobi": {"lat": -1.2921, "lon": 36.8219},
    "New York": {"lat": 40.7128, "lon": -74.0060},
    "London": {"lat": 51.5074, "lon": -0.1278},
    "Tokyo": {"lat": 35.6762, "lon": 139.6503},
    "Sydney": {"lat": -33.8688, "lon": 151.2093}
}

def fetch_and_save_bronze():
    # 1. Prepare batch coordinates
    latitudes = ",".join([str(city["lat"]) for city in CITIES.values()])
    longitudes = ",".join([str(city["lon"]) for city in CITIES.values()])
    
    params = {
        "latitude": latitudes,
        "longitude": longitudes,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "auto"
    }
    
    try:
        print(f"[{datetime.now()}] Fetching live global weather matrices...")
        response = requests.get(API_URL, params=params)
        response.raise_for_status()
        raw_api_response = response.json()
        
        # 2. Package into a pristine Bronze Record
        # We save the raw payload untouched, plus mandatory lineage metadata
        bronze_record = {
            "_ingested_at": datetime.utcnow().isoformat() + "Z",
            "_source": "open-meteo-api",
            "payload": raw_api_response
        }
        
        # 3. Create a local 'data' directory if it doesn't exist
        output_dir = os.path.join(os.path.dirname(__file__), "data")
        os.makedirs(output_dir, exist_ok=True)
        file_path = os.path.join(output_dir, "bronze_weather.jsonl")
        
        # 4. Append the record (simulating streaming history)
        with open(file_path, "a") as f:
            f.write(json.dumps(bronze_record) + "\n")
            
        print(f"Success! Raw payload safely written to Bronze: {file_path}")
        
    except Exception as e:
        print(f"CRITICAL: Ingestion pipeline failed! Error: {e}")

if __name__ == "__main__":
    fetch_and_save_bronze()