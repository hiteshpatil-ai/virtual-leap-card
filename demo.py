"""
demo.py
Run this to see the Virtual Leap Card system in action.
Demonstrates card creation, top-up, NFC journeys, and balance tracking.
"""

from src.leap_card import LeapCard
from src.nfc_simulator import NFCSimulator


def main():
    print("\n" + "="*55)
    print("   🚌  VIRTUAL LEAP CARD SYSTEM — DEMO")
    print("   Built by Hitesh Patil | github.com/hiteshpatil-ai")
    print("="*55)

    # 1. Create a new card
    print("\n📋 Step 1: Creating a new Leap Card...")
    card = LeapCard(owner_name="Hitesh Patil")
    print(f"   ✅ Card created: {card.card_id}")
    print(f"   👤 Owner: {card.owner_name}")
    print(f"   💳 Balance: €{card.balance:.2f}")

    # 2. Top up
    print("\n💳 Step 2: Topping up €20.00...")
    result = card.top_up(20.00)
    print(f"   ✅ {result['message']}")
    print(f"   💳 New balance: €{result['new_balance']:.2f}")

    # 3. Initialise NFC simulator
    print("\n📡 Step 3: Initialising NFC Simulator...")
    simulator = NFCSimulator()
    print(f"   ✅ {len(simulator.readers)} NFC readers loaded across Dublin transport network.")

    # 4. Simulate Luas journey
    simulator.run_journey(
        card=card,
        transport_type="luas",
        from_stop="Sandyford",
        to_stop="St. Stephen's Green",
        route="Luas Green Line"
    )

    # 5. Simulate Bus journey
    simulator.run_journey(
        card=card,
        transport_type="bus",
        from_stop="O'Connell St",
        to_stop="Rathmines",
        route="Route 14"
    )

    # 6. Simulate DART journey
    simulator.run_journey(
        card=card,
        transport_type="dart",
        from_stop="Pearse",
        to_stop="Howth Junction",
        route="DART Northbound"
    )

    # 7. Check final balance
    print("\n" + "="*55)
    print("   📊 FINAL CARD SUMMARY")
    print("="*55)
    balance_info = card.get_balance()
    print(f"   Card ID    : {balance_info['card_id']}")
    print(f"   Owner      : {balance_info['owner']}")
    print(f"   Balance    : €{balance_info['balance']:.2f}")
    print(f"   Status     : {'Active ✅' if balance_info['is_active'] else 'Inactive ❌'}")

    print("\n   📜 Journey History:")
    for j in card.get_journey_history():
        status = "✅" if j["status"] == "completed" else "🔄"
        print(f"   {status} [{j['transport_type'].upper()}] {j['tap_in_stop']} → {j.get('tap_out_stop', 'In progress')} | €{j['fare']:.2f}")

    # 8. Save card state
    card.save("data/my_card.json")
    print("\n   💾 Card state saved to data/my_card.json")
    print("\n" + "="*55)
    print("   Demo complete. Run `python -m src.api` to start the REST API.")
    print("="*55 + "\n")


if __name__ == "__main__":
    main()
