"""
nfc_simulator.py
Simulates NFC tap events for the Virtual Leap Card system.
Emulates the NFC communication layer between a card and a reader.
"""

import time
import random
import hashlib
from datetime import datetime
from src.leap_card import LeapCard


class NFCReader:
    """
    Simulates an NFC reader at a bus stop, Luas stop, or DART station.
    """

    READER_TYPES = ["tap_in", "tap_out", "balance_check"]

    def __init__(self, reader_id: str, location: str, transport_type: str):
        self.reader_id = reader_id
        self.location = location
        self.transport_type = transport_type
        self.last_tap_time = None
        self.tap_log = []

    def simulate_tap(self, card: LeapCard, reader_type: str = "tap_in", route: str = "Route 39A") -> dict:
        """
        Simulate an NFC tap event between card and reader.
        Includes realistic NFC handshake delay.
        """
        print(f"\n[NFC] 📡 Card detected at reader: {self.location}")
        print(f"[NFC] 🔄 Establishing NFC connection...")
        time.sleep(0.3)  # Simulate NFC handshake (~300ms)

        # Generate NFC session token
        session_token = self._generate_session_token(card.card_id)
        print(f"[NFC] ✅ Session established: {session_token[:12]}...")

        # Authenticate card
        auth = self._authenticate_card(card)
        if not auth["success"]:
            print(f"[NFC] ❌ Authentication failed: {auth['message']}")
            return auth

        print(f"[NFC] 🔐 Card authenticated: {card.card_id}")

        # Process the tap
        if reader_type == "tap_in":
            result = card.tap_in(self.transport_type, route, self.location)
        elif reader_type == "balance_check":
            result = card.get_balance()
            result["success"] = True
        else:
            result = {"success": False, "message": "Unknown reader type."}

        # Log the tap event
        tap_event = {
            "session_token": session_token,
            "reader_id": self.reader_id,
            "location": self.location,
            "transport_type": self.transport_type,
            "reader_type": reader_type,
            "card_id": card.card_id,
            "result": result,
            "timestamp": datetime.now().isoformat()
        }
        self.tap_log.append(tap_event)
        self.last_tap_time = datetime.now()

        # Display result
        if result.get("success"):
            print(f"[NFC] 💚 TAP ACCEPTED — {result.get('message', '')}")
            if "remaining_balance" in result:
                print(f"[NFC] 💳 Remaining balance: €{result['remaining_balance']:.2f}")
        else:
            print(f"[NFC] 🔴 TAP REJECTED — {result.get('message', '')}")

        return result

    def simulate_tap_out(self, card: LeapCard, journey_id: str) -> dict:
        """Simulate NFC tap-out event."""
        print(f"\n[NFC] 📡 Tap-out detected at: {self.location}")
        time.sleep(0.2)
        result = card.tap_out(journey_id, self.location)
        if result.get("success"):
            print(f"[NFC] 💚 TAP-OUT ACCEPTED — Journey complete.")
            print(f"[NFC] 💳 Balance: €{result['remaining_balance']:.2f}")
        return result

    def _authenticate_card(self, card: LeapCard) -> dict:
        """Simulate card authentication check."""
        if not card.is_active:
            return {"success": False, "message": "Card is blocked or inactive."}
        if card.balance < 0:
            return {"success": False, "message": "Card balance invalid."}
        return {"success": True}

    def _generate_session_token(self, card_id: str) -> str:
        """Generate a unique NFC session token."""
        raw = f"{card_id}{datetime.now().isoformat()}{random.random()}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def get_tap_log(self) -> list:
        return self.tap_log


class NFCSimulator:
    """
    High-level simulator that runs full journey scenarios
    across Dublin transport network stops.
    """

    # Dublin transport stops
    DUBLIN_STOPS = {
        "bus": ["O'Connell St", "Dame St", "Rathmines", "Ranelagh", "Dundrum", "Tallaght"],
        "luas": ["Stillorgan", "Sandyford", "Windy Arbour", "Milltown", "Cowper", "Beechwood", "Ranelagh", "Charlemont", "St. Stephen's Green"],
        "dart": ["Pearse", "Tara St", "Connolly", "Clontarf Road", "Killester", "Harmonstown", "Raheny", "Kilbarrack", "Howth Junction"],
        "commuter_rail": ["Heuston", "Connolly", "Dundrum", "Stillorgan", "Bray", "Greystones"]
    }

    def __init__(self):
        self.readers = {}
        self._setup_readers()

    def _setup_readers(self):
        """Initialise NFC readers at key Dublin stops."""
        for transport, stops in self.DUBLIN_STOPS.items():
            for stop in stops:
                reader_id = f"{transport[:3].upper()}-{stop[:3].upper()}-001"
                self.readers[f"{transport}_{stop}"] = NFCReader(
                    reader_id=reader_id,
                    location=stop,
                    transport_type=transport
                )

    def run_journey(self, card: LeapCard, transport_type: str, from_stop: str, to_stop: str, route: str = "") -> dict:
        """
        Simulate a complete journey: tap-in → travel → tap-out.
        """
        print(f"\n{'='*55}")
        print(f"  🚌 JOURNEY: {from_stop} → {to_stop} ({transport_type.upper()})")
        print(f"{'='*55}")

        tap_in_reader = self.readers.get(f"{transport_type}_{from_stop}")
        tap_out_reader = self.readers.get(f"{transport_type}_{to_stop}")

        if not tap_in_reader:
            return {"success": False, "message": f"No reader found at {from_stop}"}

        tap_in_result = tap_in_reader.simulate_tap(card, reader_type="tap_in", route=route)

        if not tap_in_result.get("success"):
            return tap_in_result

        journey_id = tap_in_result.get("journey_id")

        # Simulate travel time
        travel_time = random.uniform(5, 20)
        print(f"\n[JOURNEY] 🚌 Travelling... ({travel_time:.1f} min simulated)")
        time.sleep(0.5)

        if tap_out_reader:
            tap_out_result = tap_out_reader.simulate_tap_out(card, journey_id)
            return {
                "success": True,
                "tap_in": tap_in_result,
                "tap_out": tap_out_result,
                "journey_id": journey_id
            }

        return {"success": True, "tap_in": tap_in_result, "journey_id": journey_id}

    def check_balance(self, card: LeapCard, stop: str = "O'Connell St") -> dict:
        """Check card balance at a reader."""
        reader = self.readers.get(f"bus_{stop}")
        if reader:
            return reader.simulate_tap(card, reader_type="balance_check")
        return card.get_balance()
