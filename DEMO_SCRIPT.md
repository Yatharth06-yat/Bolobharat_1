# Arthiq Demo Script (Hackathon Stage Presentation)
**Duration**: 5–6 Minutes
**Theme**: One Voice. Every Service. One AI Assistant.

---

## Before Going on Stage

1. Start the server:
   ```bash
   python3 demo_reset.py
   uvicorn api.main:app --reload --port 8000
   ```
2. Open two browser tabs:
   - **Tab 1**: `http://localhost:8000/` (Voice Assistant with animated Orb)
   - **Tab 2**: `http://localhost:8000/dashboard` (SaaS Dashboard & Delivery Stepper)
3. Test your microphone once. Default language is **Hindi (hi-IN)**.
4. Have sound unmuted so the audience can clearly hear Arthiq speak back every response!

---

## Scenario 1: Food Ordering (Swiggy) — 1.5 min

1. On Tab 1 (`/`), press the **Microphone** button.
2. **Say**:
   > *"McDonald's se burger aur cold coffee order karo"*
3. **Arthiq responds via voice**:
   > *"आपका Swiggy ऑर्डर: 1x McVeggie Burger, 1x Cold Coffee। कुल राशि ₹291.45 है। क्या मैं ऑर्डर प्लेस कर दूँ?"*
4. Point out to judges:
   - AI extracted both items from the sentence.
   - Prices, taxes, and totals were calculated deterministically in backend code.
   - Explicit confirmation is requested before any order is finalized.
5. Press Mic and **Say**:
   > *"Haan"*
6. **Arthiq responds**:
   > *"आपका Swiggy ऑर्डर सफलतापूर्वक प्लेस हो गया है! ऑर्डर आईडी ORD-SWI-...। अनुमानित डिलीवरी समय 25 मिनट।"*
7. Switch to **Tab 2 (`/dashboard`)**:
   - Show the active order card updating in real time!
   - Click **"Advance Status Step"**: Stepper moves from *Confirmed* → *Preparing* → *Out for Delivery*.

---

## Scenario 2: Instant Grocery Shopping (Blinkit) — 1 min

1. On Tab 1, press Mic.
2. **Say**:
   > *"Ghar ke liye milk, bread aur eggs order kar do"*
3. **Arthiq responds via voice**:
   > *"आपका Blinkit ऑर्डर: 1x Milk, 1x Bread, 1x Eggs। कुल राशि ₹185 है। क्या मैं ऑर्डर प्लेस कर दूँ?"*
4. Press Mic and **Say**:
   > *"Haan confirm"*
5. **Arthiq responds**:
   > *"आपका Blinkit ऑर्डर सफलतापूर्वक प्लेस हो गया है! अनुमानित डिलीवरी समय 10 मिनट।"*

---

## Scenario 3: Ride Booking & Comparison (Uber / Rapido) — 1.5 min

1. Press Mic.
2. **Say**:
   > *"Mujhe airport jaana hai, cheapest cab dikhao"*
3. **Arthiq responds via voice**:
   > *"Vijay Nagar, Indore से Indore Airport (IDR) के लिए Rapido (Rapido Bike) पर ₹187 उपलब्ध है। क्या मैं यह राइड कन्फर्म कर दूँ?"*
4. Press Mic and **Say**:
   > *"Haan book kar do"*
5. **Arthiq responds**:
   > *"आपकी Rapido कैब बुक हो गई है! ड्राइवर: Rajesh Sharma (Maruti WagonR MP 09 AB 1234)। OTP है 9643।"*
6. Switch to **Tab 2 (`/dashboard`)**:
   - Show the Ride Card displaying Driver Name, Vehicle Number, and OTP!

---

## Scenario 4: Context Awareness ("One More") — 45 sec

1. Press Mic.
2. **Say**:
   > *"Ek aur add kar do"*
3. Point out: Arthiq understands "Ek aur" refers to the active item in the conversation without re-asking!

---

## Scenario 5: Live Tracking — 45 sec

1. Press Mic.
2. **Say**:
   > *"Mera last order track karo"*
3. **Arthiq responds**:
   > *"आपका ऑर्डर अभी 'PREPARING' स्थिति में है। डिलीवरी पार्टनर रास्ते में है।"*

---

## Scenario 6: Multilingual Switch (Marathi / Gujarati) — 30 sec

1. Click **Language** button → Select **मराठी (Marathi)**.
2. **Say**:
   > *"मला बर्गर ऑर्डर करायचा आहे"*
3. **Arthiq responds in native Marathi speech**:
   > *"McVeggie Burger कार्टमध्ये जोडले गेले. एकूण रक्कम ₹149. ऑर्डर कन्फर्म करायची का?"*

---

## Closing Pitch (15 sec)
> *"No more switching between 8 apps. One voice. Every service. One AI assistant. That is Arthiq."*
