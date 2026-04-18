"""
api.py
FastAPI REST API for the Virtual Leap Card system.
Exposes endpoints for card management, top-up, and journey simulation.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uvicorn
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.leap_card import LeapCard
from src.nfc_simulator import NFCSimulator

app = FastAPI(
    title="Virtual Leap Card API",
    description="A Python-based simulation of the Dublin TFI Leap Card system with NFC emulation.",
    version="1.0.0"
)

# In-memory card store (replace with DB in production)
cards: dict = {}
simulator = NFCSimulator()


# --- Request Models ---

class CreateCardRequest(BaseModel):
    owner_name: str

class TopUpRequest(BaseModel):
    amount: float

class JourneyRequest(BaseModel):
    transport_type: str   # bus, luas, dart, commuter_rail
    from_stop: str
    to_stop: str
    route: Optional[str] = ""

class TapOutRequest(BaseModel):
    journey_id: str
    stop: str


# --- Endpoints ---

@app.get("/")
def root():
    return {
        "message": "Virtual Leap Card API is running.",
        "docs": "/docs",
        "github": "https://github.com/hiteshpatil-ai/virtual-leap-card"
    }

@app.post("/cards/create")
def create_card(request: CreateCardRequest):
    """Create a new virtual Leap Card."""
    card = LeapCard(owner_name=request.owner_name)
    cards[card.card_id] = card
    return {
        "card_id": card.card_id,
        "owner": card.owner_name,
        "balance": card.balance,
        "message": "Leap Card created successfully."
    }

@app.get("/cards/{card_id}")
def get_card(card_id: str):
    """Get card details and current balance."""
    card = _get_card_or_404(card_id)
    return card.get_balance()

@app.post("/cards/{card_id}/topup")
def top_up(card_id: str, request: TopUpRequest):
    """Top up a Leap Card."""
    card = _get_card_or_404(card_id)
    result = card.top_up(request.amount)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.post("/cards/{card_id}/journey")
def run_journey(card_id: str, request: JourneyRequest):
    """Simulate a full NFC tap-in/tap-out journey."""
    card = _get_card_or_404(card_id)
    result = simulator.run_journey(
        card=card,
        transport_type=request.transport_type,
        from_stop=request.from_stop,
        to_stop=request.to_stop,
        route=request.route
    )
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("message", "Journey failed."))
    return result

@app.post("/cards/{card_id}/tapout")
def tap_out(card_id: str, request: TapOutRequest):
    """Manually tap out of a journey."""
    card = _get_card_or_404(card_id)
    result = card.tap_out(request.journey_id, request.stop)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.get("/cards/{card_id}/journeys")
def get_journeys(card_id: str, limit: int = 10):
    """Get journey history for a card."""
    card = _get_card_or_404(card_id)
    return {"card_id": card_id, "journeys": card.get_journey_history(limit)}

@app.delete("/cards/{card_id}")
def deactivate_card(card_id: str):
    """Deactivate a Leap Card."""
    card = _get_card_or_404(card_id)
    return card.deactivate()

@app.get("/stops/{transport_type}")
def get_stops(transport_type: str):
    """List available stops for a transport type."""
    stops = NFCSimulator.DUBLIN_STOPS.get(transport_type.lower())
    if not stops:
        raise HTTPException(status_code=404, detail=f"Transport type '{transport_type}' not found.")
    return {"transport_type": transport_type, "stops": stops}


# --- Helper ---

def _get_card_or_404(card_id: str) -> LeapCard:
    card = cards.get(card_id.upper())
    if not card:
        raise HTTPException(status_code=404, detail=f"Card {card_id} not found.")
    return card


if __name__ == "__main__":
    uvicorn.run("src.api:app", host="0.0.0.0", port=8000, reload=True)
