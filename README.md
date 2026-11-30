# ARTHIQ · Universal Voice-First AI Assistant
> **One Voice. Every Service. One AI Assistant.**
> Built for the Paytm Build for India AI Hackathon.

Arthiq transforms fragmented digital commerce into a single conversational interface. Instead of switching between Swiggy, Zomato, Blinkit, Zepto, Instamart, Ola, Uber, and Rapido, users simply **speak naturally in their mother tongue**. The AI understands the user's intent, retrieves live catalog options or ride fares, calculates prices and taxes deterministically in backend code, collects explicit spoken confirmation, and executes the operations with natural voice read-back.

---

## 🌟 Key Highlights

- 🎙️ **Voice-First by Default**: Every AI response is spoken aloud with high-fidelity speech synthesis, accompanied by live transcript captions and animated waveforms.
- 🇮🇳 **Deep Multilingual Support**: Hindi, English, Hinglish, Marathi, Gujarati, and other major Indian languages.
- 🍔 **Food Ordering**: Search menus and order food across **Swiggy** and **Zomato** (Burgers, Pizzas, Biryani, Coffee).
- ⚡ **10-Minute Grocery Delivery**: Instant essentials, dairy, and produce across **Blinkit**, **Zepto**, and **Swiggy Instamart**. Includes real-time price comparison!
- 🚖 **Unified Ride Booking**: Compare fares and ETAs across **Ola**, **Uber**, and **Rapido** (Bike, Auto, Mini, Sedan) with driver assignment and OTP.
- 🛡️ **Explicit Confirmation & Safety**: The AI never places orders or charges money without explicit user confirmation ("Haan" / "Confirm"). The LLM never writes to the database directly.
- ⚡ **Sub-300ms Turnaround**: Hybrid low-latency intent engine combining regex/keyword matching with Sarvam LLM and fallback Web Speech API.
- 📊 **Modern SaaS Dashboard**: Sleek, production-quality dashboard with live status steppers, interactive map widgets, and append-only activity audit trail.

---

## 🏗️ Architecture & Core Principles

```
User Voice Input (Hindi / English / Hinglish)
       │
       ▼
Speech-to-Text (Sarvam Saaras:v4 / Web Speech API)
       │
       ▼
Session Context & Memory Manager (Multi-turn state)
       │
       ▼
Intent Classification & Parameter Extraction (Fast Rule Engine + Sarvam LLM)
       │
       ▼
Deterministic Tool Execution (Backend Python code: Cart, Catalog, Fares, Taxes)
       │
       ▼
Explicit Spoken Confirmation Gate ("Haan" / "Cancel")
       │
       ▼
Transaction Finalization (Orders / Rides / Paytm UPI)
       │
       ▼
Natural Voice Read-Back (Sarvam Bulbul:v3 / Speech Synthesis)
```

### Safety & Guardrails
1. **Code decides numbers**: Prices, taxes, quantities, discounts, and OTPs are calculated by backend Python code, never hallucinated by an LLM.
2. **Explicit Confirmation**: Irreversible actions (order placement, cab booking) always require an explicit "Yes" / "Haan" from the user.
3. **Transparent Integration Modes**: Real APIs, clearly labeled Demo Simulators, and Unavailable fallbacks are visibly distinguished.

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.12 and 3.13)
- Modern web browser (Chrome, Edge, or Safari with microphone access)

### 2. Installation
```bash
# Clone or navigate to the repository
cd PAYTM_AI_HACKTHON--main

# Install dependencies
pip install fastapi "uvicorn[standard]" sqlalchemy pydantic httpx python-dotenv python-multipart
```

### 3. Environment Configuration
Create or verify `.env`:
```env
SARVAM_API_KEY=your_sarvam_api_key_here
SARVAM_LLM_MODEL=sarvam-105b
DATABASE_URL=sqlite:///arthiq.db
```
*(Note: If no Sarvam key is provided or the machine is offline, the assistant automatically uses the built-in browser Web Speech API for 100% reliable voice input and spoken output!)*

### 4. Database Setup & Demo Reset
```bash
python3 demo_reset.py
```

### 5. Start the Server
```bash
uvicorn api.main:app --reload --port 8000
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser!

---

## 🖥️ Web Navigation & Pages

| Route | Page | Purpose |
|---|---|---|
| `/` | **Voice Assistant** | Central interactive voice orb, speech recognition, spoken output, suggestions |
| `/dashboard` | **SaaS Dashboard** | Live order delivery tracker, active ride cards, demo simulation controls |
| `/services` | **Service Explorer** | Catalog browser for Swiggy, Zomato, Blinkit, Zepto with price comparison |
| `/cart` | **My Cart** | Centralized cart with item customization, delivery fee, and Paytm UPI checkout |
| `/orders` | **Orders & Tracking** | Food and grocery order history with interactive stage progress bar |
| `/rides` | **Ride Tracking** | Cab booking history with driver details, car model, vehicle number, and OTP |
| `/activity` | **Activity Audit** | Append-only audit log of all voice commands and executed operations |
| `/settings` | **User Settings** | Preferred voice language, dietary options, and one-click demo database reset |

---

## 🧪 Automated Testing

Run the comprehensive test suite (12 automated tests covering DB, Voice Turns, Food, Grocery, Rides, Confirmations, and HTML endpoints):

```bash
python3 run_tests.py
```

Expected output:
```
test_01_seed_and_providers ... ✓ Providers and database seed verified (ok)
test_02_products_catalog ... ✓ Catalog API verified (ok)
test_03_price_comparison ... ✓ Price comparison verified (ok)
test_04_cart_operations ... ✓ Cart operations verified (ok)
test_05_food_voice_turn_and_confirm ... ✓ Food ordering and confirmation turn verified (ok)
test_06_grocery_voice_ordering ... ✓ Grocery ordering turn verified (ok)
test_07_ride_estimation_and_booking ... ✓ Ride estimation and booking verified (ok)
test_08_rejection_cancellation ... ✓ Rejection & action cancellation verified (ok)
test_09_tracking_workflow ... ✓ Tracking workflow verified (ok)
test_10_multilingual_support ... ✓ Multilingual (Hindi, English, Marathi, Gujarati) verified (ok)
test_11_demo_simulation_and_status ... ✓ Demo simulation and status verified (ok)
test_12_all_html_pages ... ✓ All HTML dashboard & service pages load (HTTP 200) (ok)

Ran 12 tests in 0.35s - OK
```

---

## 📁 Project Structure

```
├── agent/                  # Conversational AI & Orchestration
│   ├── extract.py          # Hybrid Intent & entity extraction (Regex + Sarvam LLM)
│   ├── llm.py              # Low-latency direct HTTPX Sarvam LLM client
│   ├── memory.py           # Multi-turn context & pending action session manager
│   ├── pipeline.py         # Main conversational turn handler & dispatcher
│   └── schema.py           # Pydantic extraction & data models
├── api/                    # FastAPI routes & web handlers
│   ├── activity.py         # Activity audit log API
│   ├── cart.py             # Shopping cart operations API
│   ├── demo.py             # Demo simulation & status API
│   ├── main.py             # Application entrypoint & static mounting
│   ├── orders.py           # Order placement & tracking API
│   ├── rides.py            # Ride fare comparison & booking API
│   ├── services.py         # Service catalog & provider query API
│   └── user.py             # User profile & language preferences API
├── db/                     # SQLAlchemy 2.0 Database Layer
│   ├── models.py           # Users, Providers, Products, Carts, Orders, Rides
│   ├── seed.py             # Realistic sample seed data for Indian commerce
│   └── session.py          # SQLite / PostgreSQL engine & session factory
├── integrations/           # Modular Service Provider Adapters
│   ├── base.py             # Base integration interface & ProviderMode (REAL/DEMO)
│   ├── food.py             # Swiggy & Zomato adapters
│   ├── grocery.py          # Blinkit, Zepto, Instamart adapters
│   ├── manager.py          # Central registry & aggregator
│   └── rides.py            # Ola, Uber, Rapido adapters
├── tools/                  # Deterministic Backend Execution Tools
│   ├── cart_tools.py       # Cart math, taxes, discounts, delivery calculation
│   ├── order_tools.py      # Order creation, status updates, cancellations
│   └── ride_tools.py       # Cab fare calculation, driver assignment, OTP
├── voice/                  # Speech Infrastructure
│   ├── confirm_vocab.py    # Multilingual affirmation & cancellation dictionaries
│   ├── stt.py              # Speech-to-text integration (Sarvam Saaras:v4)
│   ├── tts.py              # Text-to-speech integration (Sarvam Bulbul:v3)
│   └── templates.py        # Spoken response templates (hi, en, mr, gu)
├── web/                    # Modern SaaS Frontend Pages
│   ├── activity.html       # Audit trail page
│   ├── cart.html           # Cart & checkout interface
│   ├── dashboard.html      # Central SaaS dashboard & demo controls
│   ├── index.html          # Interactive voice orb & assistant interface
│   ├── orders.html         # Delivery tracking with progress stepper
│   ├── rides.html          # Ride tracking with driver & OTP card
│   ├── services.html       # Service catalog browser
│   └── settings.html       # User profile & settings
├── demo_reset.py           # Clean database initialization script
└── run_tests.py            # Zero-dependency test runner
```

---

## 🏆 Hackathon Demo Scenarios

See **[DEMO_SCRIPT.md](file:///Users/yatharthgupta/Downloads/PAYTM_AI_HACKTHON--main/DEMO_SCRIPT.md)** for detailed spoken cues and timing.

1. **Food Ordering**: *"McDonald's se burger aur cold coffee order karo"* → read-back ₹291.45 → *"Haan"* → Order placed on Swiggy!
2. **Instant Grocery**: *"Ghar ke liye milk, bread aur eggs order kar do"* → ₹185 total on Blinkit → *"Confirm"* → Placed!
3. **Cab Booking**: *"Mujhe airport jaana hai, cheapest cab dikhao"* → Rapido Bike ₹187 / Uber Go ₹220 → *"Haan book kar do"* → Driver assigned with OTP!
4. **Context Awareness**: *"Ek aur add kar do"* → Understands previous item and increments quantity without re-asking!
5. **Live Tracking**: *"Mera last order track karo"* → Status report with active stepper!
6. **Graceful Cancellation**: *"Nahi, cancel kar do"* → Stops pending action smoothly.

---

## 🔒 Security & Privacy

- **No payment secret storage**: UPI PINs, CVVs, passwords, and OTPs are never stored or logged.
- **Append-only audit**: Every action, tool execution, and decision is recorded in `activity_logs`.
- **Untrusted input sanitization**: Spoken text and external API responses are validated using strict Pydantic schemas.
- **Idempotency**: All orders and rides use unique reference keys (`ORD-SWG-...`, `RIDE-UBR-...`) to prevent duplicate transactions.
