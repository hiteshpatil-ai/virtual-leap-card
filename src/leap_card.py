"""
leap_card.py
Core Virtual Leap Card logic — balance management, journey tracking, top-up.
"""

import uuid
import json
from datetime import datetime


class LeapCard:
    """
    Simulates a Dublin TFI Leap Card with balance, journey history, and top-up.
    """

    MAX_BALANCE = 90.00  # TFI max balance limit (EUR)
    MIN_FARE = 0.00

    def __init__(self, card_id: str = None, owner_name: str = ""):
        self.card_id = card_id or str(uuid.uuid4())[:8].upper()
        self.owner_name = owner_name
        self.balance = 0.00
        self.journeys = []
        self.top_up_history = []
        self.is_active = True
        self.created_at = datetime.now().isoformat()

    def top_up(self, amount: float) -> dict:
        """Top up the Leap Card balance."""
        if not self.is_active:
            return {"success": False, "message": "Card is inactive."}
        if amount <= 0:
            return {"success": False, "message": "Top-up amount must be greater than 0."}
        if self.balance + amount > self.MAX_BALANCE:
            return {
                "success": False,
                "message": f"Top-up would exceed maximum balance of €{self.MAX_BALANCE:.2f}."
            }

        self.balance = round(self.balance + amount, 2)
        record = {
            "amount": amount,
            "balance_after": self.balance,
            "timestamp": datetime.now().isoformat()
        }
        self.top_up_history.append(record)
        return {
            "success": True,
            "message": f"Top-up of €{amount:.2f} successful.",
            "new_balance": self.balance
        }

    def tap_in(self, transport_type: str, route: str, stop: str) -> dict:
        """Simulate tapping in at a stop or station."""
        if not self.is_active:
            return {"success": False, "message": "Card is inactive."}

        fare = self._calculate_fare(transport_type)

        if self.balance < fare:
            return {
                "success": False,
                "message": f"Insufficient balance. Current balance: €{self.balance:.2f}. Required: €{fare:.2f}."
            }

        self.balance = round(self.balance - fare, 2)
        journey = {
            "journey_id": str(uuid.uuid4())[:8].upper(),
            "transport_type": transport_type,
            "route": route,
            "tap_in_stop": stop,
            "tap_out_stop": None,
            "fare": fare,
            "balance_after": self.balance,
            "status": "in_progress",
            "tap_in_time": datetime.now().isoformat(),
            "tap_out_time": None
        }
        self.journeys.append(journey)
        return {
            "success": True,
            "message": f"Tapped in at {stop} on {transport_type} route {route}.",
            "fare_charged": fare,
            "remaining_balance": self.balance,
            "journey_id": journey["journey_id"]
        }

    def tap_out(self, journey_id: str, stop: str) -> dict:
        """Simulate tapping out at a stop or station."""
        journey = next((j for j in self.journeys if j["journey_id"] == journey_id), None)
        if not journey:
            return {"success": False, "message": "Journey not found."}
        if journey["status"] != "in_progress":
            return {"success": False, "message": "Journey already completed."}

        journey["tap_out_stop"] = stop
        journey["tap_out_time"] = datetime.now().isoformat()
        journey["status"] = "completed"

        return {
            "success": True,
            "message": f"Tapped out at {stop}. Journey complete.",
            "journey_id": journey_id,
            "fare_paid": journey["fare"],
            "remaining_balance": self.balance
        }

    def get_balance(self) -> dict:
        """Return current balance."""
        return {
            "card_id": self.card_id,
            "owner": self.owner_name,
            "balance": self.balance,
            "is_active": self.is_active
        }

    def get_journey_history(self, limit: int = 10) -> list:
        """Return recent journey history."""
        return self.journeys[-limit:]

    def deactivate(self) -> dict:
        """Deactivate the card."""
        self.is_active = False
        return {"success": True, "message": f"Card {self.card_id} has been deactivated."}

    def to_dict(self) -> dict:
        """Serialise card state to dictionary."""
        return {
            "card_id": self.card_id,
            "owner_name": self.owner_name,
            "balance": self.balance,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "journeys": self.journeys,
            "top_up_history": self.top_up_history
        }

    def save(self, filepath: str):
        """Save card state to a JSON file."""
        with open(filepath, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, filepath: str) -> "LeapCard":
        """Load card state from a JSON file."""
        with open(filepath, "r") as f:
            data = json.load(f)
        card = cls(card_id=data["card_id"], owner_name=data["owner_name"])
        card.balance = data["balance"]
        card.is_active = data["is_active"]
        card.created_at = data["created_at"]
        card.journeys = data["journeys"]
        card.top_up_history = data["top_up_history"]
        return card

    def _calculate_fare(self, transport_type: str) -> float:
        """Calculate fare based on transport type (TFI approximate fares)."""
        fares = {
            "bus": 2.00,
            "luas": 2.10,
            "dart": 2.50,
            "commuter_rail": 3.00,
            "intercity": 5.00
        }
        return fares.get(transport_type.lower(), 2.00)

    def __repr__(self):
        return f"<LeapCard id={self.card_id} owner={self.owner_name} balance=€{self.balance:.2f}>"
