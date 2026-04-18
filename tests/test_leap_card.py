"""
test_leap_card.py
Unit tests for the Virtual Leap Card system.
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.leap_card import LeapCard


def make_card(balance=20.0):
    card = LeapCard(owner_name="Test User")
    if balance > 0:
        card.top_up(balance)
    return card


# --- Top-up tests ---

def test_topup_success():
    card = LeapCard()
    result = card.top_up(10.00)
    assert result["success"] is True
    assert card.balance == 10.00

def test_topup_exceeds_max():
    card = LeapCard()
    result = card.top_up(100.00)
    assert result["success"] is False

def test_topup_negative():
    card = LeapCard()
    result = card.top_up(-5.00)
    assert result["success"] is False

def test_topup_inactive_card():
    card = LeapCard()
    card.deactivate()
    result = card.top_up(10.00)
    assert result["success"] is False


# --- Journey tests ---

def test_tap_in_success():
    card = make_card(20.0)
    result = card.tap_in("bus", "Route 39A", "O'Connell St")
    assert result["success"] is True
    assert "journey_id" in result
    assert card.balance == 18.00

def test_tap_in_insufficient_balance():
    card = make_card(1.00)
    result = card.tap_in("dart", "DART", "Pearse")
    assert result["success"] is False

def test_tap_out_success():
    card = make_card(20.0)
    tap_in = card.tap_in("luas", "Green Line", "Sandyford")
    journey_id = tap_in["journey_id"]
    result = card.tap_out(journey_id, "St. Stephen's Green")
    assert result["success"] is True
    assert result["journey_id"] == journey_id

def test_tap_out_invalid_journey():
    card = make_card(20.0)
    result = card.tap_out("INVALID123", "Somewhere")
    assert result["success"] is False

def test_multiple_journeys():
    card = make_card(50.0)
    for _ in range(3):
        card.tap_in("bus", "Route 14", "Dame St")
    assert len(card.journeys) == 3


# --- Balance tests ---

def test_balance_after_topup():
    card = LeapCard()
    card.top_up(15.00)
    card.top_up(5.00)
    assert card.balance == 20.00

def test_balance_deducted_on_tap():
    card = make_card(10.00)
    card.tap_in("bus", "Route 40", "Parnell St")
    assert card.balance == 8.00


# --- Card state tests ---

def test_deactivate_card():
    card = LeapCard()
    result = card.deactivate()
    assert result["success"] is True
    assert card.is_active is False

def test_save_and_load(tmp_path):
    card = make_card(30.0)
    card.tap_in("bus", "Route 46A", "Donnybrook")
    filepath = str(tmp_path / "test_card.json")
    card.save(filepath)
    loaded = LeapCard.load(filepath)
    assert loaded.card_id == card.card_id
    assert loaded.balance == card.balance
    assert len(loaded.journeys) == len(card.journeys)

def test_journey_history_limit():
    card = make_card(90.0)
    for _ in range(15):
        card.top_up(5.00) if card.balance < 5 else None
        card.tap_in("bus", "Route 1", "Stop A")
    history = card.get_journey_history(limit=5)
    assert len(history) == 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
