# Service Integration Guide

## 1. Provider Abstraction Model

Arthiq uses an extensible provider adapter architecture located in `integrations/`.
Every integrated service extends `BaseIntegration` and operates in one of three clearly defined modes:

| Mode | Label | Description |
|---|---|---|
| **REAL** | `🟢 Real API` | Connected to production partner APIs with authorized OAuth / API tokens. |
| **DEMO** | `🟡 Demo Mode` | Realistic simulated transactions using seeded catalog and location data. Displayed with a visible DEMO badge. |
| **UNAVAILABLE** | `⚪ Unavailable` | Service is currently disabled or unsupported. Explains limitations to user and offers official app redirect. |

---

## 2. Supported Service Adapters

### Food Ordering
- **SwiggyAdapter** (`integrations/food.py`):
  - Catalog lookups for restaurants (McDonald's, Domino's, etc.)
  - Cart calculation, packaging charges, restaurant partner dispatch.
- **ZomatoAdapter** (`integrations/food.py`):
  - Restaurant discovery, food search (Biryani, North Indian), dietary filtering.

### Instant Grocery
- **BlinkitAdapter** (`integrations/grocery.py`):
  - 10-minute grocery delivery (Dairy, Bakery, Staples).
- **ZeptoAdapter** (`integrations/grocery.py`):
  - Darkstore inventory check, price comparison.
- **InstamartAdapter** (`integrations/grocery.py`):
  - Swiggy Instamart daily essentials.

### Cab & Auto Booking
- **OlaAdapter** (`integrations/rides.py`):
  - Auto, Mini, Prime Sedan fare estimation based on distance.
- **UberAdapter** (`integrations/rides.py`):
  - Uber Auto, Uber Go, Uber Premier.
- **RapidoAdapter** (`integrations/rides.py`):
  - Rapido Bike Taxi, Rapido Auto with instant driver assignment & OTP.

---

## 3. How to Connect Real APIs

To switch any adapter from `DEMO` to `REAL` mode:

1. Obtain official API credentials from the service partner.
2. Add partner keys to `.env`:
   ```env
   SWIGGY_PARTNER_API_KEY=...
   UBER_SERVER_TOKEN=...
   OLA_API_KEY=...
   ```
3. Update the adapter mode in `integrations/`:
   ```python
   class SwiggyAdapter(FoodIntegration):
       def __init__(self):
           super().__init__("swiggy", "Swiggy", ProviderMode.REAL)
   ```
4. Implement the official API request in the adapter's `search_items` or `get_estimates` method.
