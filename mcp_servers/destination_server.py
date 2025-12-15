from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Destination Search MCP")

class DestinationRequest(BaseModel):
    destination: str

DESTINATIONS = {
    "barcelona": {
        "attractions": ["Sagrada Familia", "Park Güell", "La Rambla", "Gothic Quarter", "Casa Batlló"],
        "activities": ["Beach visits", "Tapas tours", "Flamenco shows", "Architecture tours", "Wine tasting"],
        "description": "Vibrant coastal city known for Gaudí architecture and Mediterranean culture"
    },
    "paris": {
        "attractions": ["Eiffel Tower", "Louvre Museum", "Notre-Dame", "Arc de Triomphe", "Montmartre"],
        "activities": ["Museum visits", "Seine river cruise", "Café culture", "Shopping", "Wine tasting"],
        "description": "The City of Light, famous for art, fashion, and romance"
    },
    "tokyo": {
        "attractions": ["Senso-ji Temple", "Shibuya Crossing", "Tokyo Tower", "Meiji Shrine", "Tsukiji Market"],
        "activities": ["Sushi making class", "Sumo wrestling", "Karaoke", "Shopping", "Temple visits"],
        "description": "Modern metropolis blending tradition and cutting-edge technology"
    },
    "new york": {
        "attractions": ["Statue of Liberty", "Central Park", "Times Square", "Brooklyn Bridge", "Empire State Building"],
        "activities": ["Broadway shows", "Museum visits", "Food tours", "Shopping", "Rooftop bars"],
        "description": "The city that never sleeps, a global hub of culture and commerce"
    }
}

@app.post("/search_destination")
def search_destination(request: DestinationRequest):
    dest = request.destination.lower()
    
    if dest in DESTINATIONS:
        return {
            "destination": request.destination,
            "found": True,
            **DESTINATIONS[dest]
        }
    else:
        return {
            "destination": request.destination,
            "found": False,
            "message": "Destination not in database. Using general recommendations.",
            "attractions": ["City center", "Local museums", "Historical sites"],
            "activities": ["Walking tours", "Local cuisine", "Cultural experiences"]
        }

@app.get("/")
def root():
    return {"service": "Destination Search", "status": "running"}

if __name__ == "__main__":
    print("🚀 Destination Search running on http://localhost:3334")
    uvicorn.run(app, host="0.0.0.0", port=3334)