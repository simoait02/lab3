from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Budget Calculator MCP")

class BudgetRequest(BaseModel):
    destination: str
    days: int

DESTINATION_COSTS = {
    "barcelona": 120, "paris": 150, "tokyo": 130,
    "new york": 180, "bali": 70, "london": 160,
    "rome": 110, "dubai": 140, "bangkok": 60,
    "sydney": 150, "amsterdam": 140, "berlin": 100
}

@app.post("/estimate_budget")
def estimate_budget(request: BudgetRequest):
    daily_cost = DESTINATION_COSTS.get(request.destination.lower(), 100)
    total_cost = daily_cost * request.days
    
    return {
        "destination": request.destination,
        "days": request.days,
        "daily_cost_usd": daily_cost,
        "total_cost_usd": total_cost,
        "breakdown": {
            "accommodation": round(daily_cost * 0.4, 2),
            "food": round(daily_cost * 0.3, 2),
            "activities": round(daily_cost * 0.2, 2),
            "transport": round(daily_cost * 0.1, 2)
        }
    }

@app.get("/")
def root():
    return {"service": "Budget Calculator", "status": "running"}

if __name__ == "__main__":
    print("🚀 Budget Calculator running on http://localhost:3333")
    uvicorn.run(app, host="0.0.0.0", port=3333)