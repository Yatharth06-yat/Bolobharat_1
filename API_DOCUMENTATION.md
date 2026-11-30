# Arthiq REST & Voice API Documentation

## 1. Conversational Voice Endpoints

### POST `/voice/turn`
Processes raw audio from user microphone, transcribes speech, executes conversational intent, and returns spoken audio.
- **Content-Type**: `multipart/form-data`
- **Parameters**:
  - `audio`: Audio file (WAV / MP3)
  - `user_id`: Integer (default 1)
  - `language`: String (e.g. `hi-IN`, `en-IN`, `mr-IN`, `gu-IN`)
- **Response**:
```json
{
  "transcript": "McDonald's se burger aur cold coffee order karo",
  "language": "hi-IN",
  "detected_language": "hi-IN",
  "state": "confirm_needed",
  "intent": "confirm_order",
  "reply": "आपका Swiggy ऑर्डर: 1x McVeggie Burger, 1x Cold Coffee। कुल राशि ₹291.45 है। क्या मैं ऑर्डर प्लेस कर दूँ?",
  "audio_b64": "<base64_encoded_audio>",
  "data": {
    "cart": { "total": 291.45, "item_count": 2, "provider": { "name": "Swiggy" } },
    "mode": "DEMO"
  }
}
```

### POST `/text/turn`
Processes typed commands or client-side speech transcripts.
- **Request Body**:
```json
{
  "user_id": 1,
  "text": "Mujhe airport jaana hai, cab book kar do",
  "language": "hi-IN"
}
```
- **Response**:
```json
{
  "transcript": "Mujhe airport jaana hai, cab book kar do",
  "language": "hi-IN",
  "state": "confirm_needed",
  "intent": "confirm_ride",
  "reply": "Vijay Nagar, Indore से Indore Airport (IDR) के लिए Rapido (Rapido Bike) पर ₹187 (लगभग 2 मिनट) उपलब्ध है। क्या मैं यह राइड कन्फर्म कर दूँ?",
  "audio_b64": "<base64_encoded_audio>",
  "data": {
    "selected_ride": { "provider_name": "Rapido", "estimated_fare": 187.0, "eta_mins": 2 }
  }
}
```

### POST `/session/reset`
Resets the conversational memory and pending action state.
- **Query / Form**: `user_id=1`
- **Response**: `{"ok": true, "message": "Conversation session reset successfully"}`

---

## 2. Services & Catalog Endpoints

### GET `/api/services/providers`
Lists all supported service providers.
- **Query**: `category` (optional: `food`, `grocery`, `ride`)
- **Response**: Array of providers with `name`, `code`, `mode`, `rating`, `logo_icon`.

### GET `/api/services/products`
Lists products from connected services.
- **Query**: `category`, `provider_id`, `q` (search term), `limit`
- **Response**: Array of product objects with prices, veg flag, unit, and preparation time.

### GET `/api/services/compare/grocery`
Compares product prices across Blinkit, Zepto, and Instamart.
- **Query**: `q` (e.g. `milk`, `bread`, `atta`)

---

## 3. Shopping Cart Endpoints

- `GET /api/cart?user_id=1`: Fetches current cart with item breakdown and taxes.
- `POST /api/cart/add`: Body `{"user_id": 1, "product_id": 1, "quantity": 1}`.
- `POST /api/cart/update`: Body `{"user_id": 1, "cart_item_id": 1, "quantity": 2}`.
- `DELETE /api/cart/remove/{item_id}?user_id=1`: Removes item.
- `POST /api/cart/clear`: Clears cart.

---

## 4. Orders & Deliveries Endpoints

- `GET /api/orders?user_id=1&limit=10`: Returns order history with status and items.
- `POST /api/orders/checkout`: Finalizes cart into confirmed order with Paytm UPI payment.
- `GET /api/orders/{order_id}`: Retrieves specific order details and items.
- `POST /api/orders/{order_id}/cancel`: Cancels eligible active order.

---

## 5. Ride Booking Endpoints

- `GET /api/rides?user_id=1`: Returns trip history.
- `GET /api/rides/estimates?pickup=Vijay+Nagar&destination=Airport`: Returns fare quotes across Ola, Uber, Rapido.
- `POST /api/rides/book`: Books selected ride and assigns driver with OTP.
- `POST /api/rides/{ride_id}/cancel`: Cancels active ride.

---

## 6. Demo & Simulation Endpoints

- `POST /api/demo/reset`: Drops and reseeds the demo database with clean sample state.
- `GET /api/demo/status`: Returns current demo metrics and connected service status.
- `POST /api/demo/simulate_step`: Advances the active order or ride status by one step for live demonstration.
