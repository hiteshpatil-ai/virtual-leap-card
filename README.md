# 🚌 Virtual Leap Card — Mobile-First Replacement for Ireland's Physical Leap Card

> **Solving a real gap: Ireland has no official virtual Leap Card on mobile.**
> London has Oyster on Apple Pay. Dublin doesn't. This project builds it.

**Built by [Hitesh Patil](https://github.com/hiteshpatil-ai)** | MSc AI @ National College of Ireland | Dublin

---

## 💡 The Problem

Ireland's TFI Leap Card is **physical only**. Unlike London's Oyster Card (available on Apple Pay / Google Pay since 2022) or transport cards in Amsterdam, Singapore, and Tokyo, Dublin commuters still carry a physical plastic card to use buses, the Luas, DART, and commuter rail.

This means:
- ❌ You can't leave home without your physical card
- ❌ Lost or forgotten card = no travel
- ❌ No real-time balance visibility on your phone
- ❌ Manual top-up required at machines or shops
- ❌ No journey history accessible on mobile

## ✅ The Solution

**Virtual Leap Card** is a Python-based mobile-first system that replaces the physical card entirely — using NFC on your smartphone to tap in and out across Dublin's transport network, just like a physical card but living entirely on your phone.

This project builds the full backend infrastructure:
- Virtual card engine (balance, journeys, top-up)
- NFC communication layer (emulating physical card ↔ reader handshake)
- REST API (ready to connect to a mobile frontend)
- Persistent card state (your card lives on your device)

> Currently in active testing phase. Mobile app interface (Flutter) in roadmap.

---

## 🎯 Features

- 💳 **Virtual Card Engine** — full Leap Card lifecycle on your phone: create, top-up, freeze, and restore
- 📡 **NFC Simulation Layer** — emulates the NFC handshake between your phone and transport readers across Dublin
- 🚌 **Full Dublin Network** — Bus, Luas, DART, Commuter Rail with real stops and TFI-approximate fares
- 🔌 **REST API Backend** — FastAPI-powered, ready to connect to iOS/Android frontend
- 📊 **Journey History** — every tap-in and tap-out logged with timestamp, route, fare, and balance
- 💾 **On-Device Persistence** — card state saved locally, no account required
- ✅ **Unit Tested** — pytest suite covering all core card and NFC logic

---

## 🏗️ Project Structure

```
virtual-leap-card/
├── src/
│   ├── leap_card.py        # Core card logic (balance, journeys, persistence)
│   ├── nfc_simulator.py    # NFC reader & journey simulation
│   └── api.py              # FastAPI REST API
├── tests/
│   └── test_leap_card.py   # pytest unit tests
├── data/                   # Saved card state (JSON)
├── demo.py                 # Run a full demo scenario
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/hiteshpatil-ai/virtual-leap-card.git
cd virtual-leap-card
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the demo

```bash
python demo.py
```

**Example output:**
```
=======================================================
   🚌  VIRTUAL LEAP CARD SYSTEM — DEMO
=======================================================

📋 Step 1: Creating a new Leap Card...
   ✅ Card created: A3F7C2B1
   👤 Owner: Hitesh Patil
   💳 Balance: €0.00

💳 Step 2: Topping up €20.00...
   ✅ Top-up of €20.00 successful.
   💳 New balance: €20.00

📡 Step 3: Initialising NFC Simulator...
   ✅ 28 NFC readers loaded across Dublin transport network.

=======================================================
  🚌 JOURNEY: Sandyford → St. Stephen's Green (LUAS)
=======================================================
[NFC] 📡 Card detected at reader: Sandyford
[NFC] 🔄 Establishing NFC connection...
[NFC] ✅ Session established: 3f9a12bc44e1...
[NFC] 🔐 Card authenticated: A3F7C2B1
[NFC] 💚 TAP ACCEPTED — Tapped in at Sandyford on luas route Luas Green Line.
[NFC] 💳 Remaining balance: €17.90
```

### 4. Start the REST API

```bash
python -m src.api
```

Then visit **http://localhost:8000/docs** for the interactive Swagger UI.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/cards/create` | Create a new Leap Card |
| `GET` | `/cards/{card_id}` | Get card balance & details |
| `POST` | `/cards/{card_id}/topup` | Top up a card |
| `POST` | `/cards/{card_id}/journey` | Simulate a full NFC journey |
| `POST` | `/cards/{card_id}/tapout` | Manual tap-out |
| `GET` | `/cards/{card_id}/journeys` | View journey history |
| `DELETE` | `/cards/{card_id}` | Deactivate a card |
| `GET` | `/stops/{transport_type}` | List stops by transport type |

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 🚌 Supported Transport Types & Fares

| Transport | Approximate Fare (TFI) |
|-----------|----------------------|
| Bus | €2.00 |
| Luas | €2.10 |
| DART | €2.50 |
| Commuter Rail | €3.00 |
| Intercity | €5.00 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Core Logic | Python 3.10+ |
| NFC Simulation | Python (hashlib, uuid, time) |
| REST API | FastAPI + Uvicorn |
| Data Validation | Pydantic |
| Testing | pytest |
| Persistence | JSON |

---

## 🔮 Roadmap

- [ ] Mobile app interface (Flutter)
- [ ] Real NFC hardware integration (Raspberry Pi + PN532 module)
- [ ] PostgreSQL backend for persistent multi-user storage
- [ ] Monthly travel analytics dashboard (Power BI / Streamlit)
- [ ] TFI API integration for live route data

---

## 👤 Author

**Hitesh Vijay Patil**
MSc Artificial Intelligence — National College of Ireland, Dublin
📧 hiteshpatil27@outlook.ie
🔗 [LinkedIn](https://linkedin.com/in/hitesh-patil) | [GitHub](https://github.com/hiteshpatil-ai)

---

## 📄 License

MIT License — free to use and modify.
