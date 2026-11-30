"""
Comprehensive Automated Test Runner for Arthiq Universal Voice-First AI Assistant.
Tests Multilingual Intent Classification, Multi-Turn Context, and No-Repeated-Welcome Bug Fixes.
"""
import unittest
from fastapi.testclient import TestClient
from api.main import app
from db.session import get_db, engine
from db.models import Base, Product, ServiceProvider
from db.seed import seed
from tools.cart_tools import add_to_cart, clear_cart
from agent.memory import reset_session
from agent.pipeline import handle


class TestUniversalAssistant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Base.metadata.create_all(engine)
        seed()
        cls.client = TestClient(app)

    def setUp(self):
        reset_session("user_1")
        reset_session("test_user")

    def test_01_seed_and_providers(self):
        db = next(get_db())
        providers = db.query(ServiceProvider).all()
        self.assertGreaterEqual(len(providers), 8)
        codes = {p.code for p in providers}
        self.assertTrue({"swiggy", "zomato", "blinkit", "zepto", "ola", "uber", "rapido"}.issubset(codes))
        print("  ✓ Providers and database seed verified")

    def test_02_products_catalog(self):
        r = self.client.get("/api/services/products")
        self.assertEqual(r.status_code, 200)
        products = r.json()
        self.assertGreater(len(products), 0)
        names = [p["name"] for p in products]
        self.assertTrue(any("Burger" in n for n in names))
        self.assertTrue(any("Milk" in n for n in names))
        print("  ✓ Catalog API verified")

    def test_03_price_comparison(self):
        r = self.client.get("/api/services/compare/grocery?q=milk")
        self.assertEqual(r.status_code, 200)
        res = r.json()
        self.assertGreater(len(res), 0)
        print("  ✓ Price comparison verified")

    def test_04_cart_operations(self):
        db = next(get_db())
        clear_cart(db, user_id=1)
        product = db.query(Product).filter(Product.name.ilike("%burger%")).first()
        self.assertIsNotNone(product)
        cart = add_to_cart(db, user_id=1, product_id=product.id, quantity=2)
        self.assertEqual(cart["item_count"], 2)
        self.assertEqual(cart["subtotal"], product.price * 2)

        r = self.client.get("/api/cart?user_id=1")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["item_count"], 2)
        print("  ✓ Cart operations verified")

    def test_05_hindi_hinglish_user_intent_matrix(self):
        """Validates all 13 Hindi, Hinglish, and English commands from the bugfix specification."""
        db = next(get_db())
        cases = [
            ("मुझे कैब बुक करनी है", "SEARCH_RIDE", "RideAgent"),
            ("Mujhe cab book karni hai", "SEARCH_RIDE", "RideAgent"),
            ("Ola book karo", "SEARCH_RIDE", "RideAgent"),
            ("Mujhe airport jaana hai", "SEARCH_RIDE", "RideAgent"),
            ("मुझे दूध चाहिए", "SEARCH_GROCERY", "GroceryAgent"),
            ("Mujhe milk chahiye", "SEARCH_GROCERY", "GroceryAgent"),
            ("Ek litre Amul milk add karo", "ADD_TO_CART", "GroceryAgent"),
            ("Bread aur eggs chahiye", "SEARCH_GROCERY", "GroceryAgent"),
            ("Mujhe pizza order karna hai", "SEARCH_FOOD", "FoodAgent"),
            ("Zomato par burger search karo", "SEARCH_FOOD", "FoodAgent"),
            ("Mera order kahan hai", "TRACK_FOOD_ORDER", "OrderTrackingAgent"),
            ("Ek aur add kar do", "UPDATE_QUANTITY", "GroceryAgent"),
            ("Hello", "GREETING", "GreetingHandler"),
        ]

        for query, exp_intent, exp_agent in cases:
            reset_session("matrix_user")
            res = handle(db, user_id=1, transcript=query, session_key="matrix_user", language_hint="hi-IN")
            self.assertEqual(res["intent"], exp_intent, f"Failed intent for: {query}")
            self.assertNotEqual(res["intent"], "GENERAL_QUERY", f"Wrongly classified as GENERAL_QUERY: {query}")
            self.assertEqual(res["agent"], exp_agent, f"Wrong agent for: {query}")
        print("  ✓ Complete Hindi & Hinglish intent matrix verified (13/13)")

    def test_06_no_repeated_welcome_message(self):
        """Verifies that two different service requests never return identical welcome responses."""
        db = next(get_db())
        reset_session("diff_user")

        r1 = handle(db, user_id=1, transcript="मुझे कैब बुक करनी है", session_key="diff_user", language_hint="hi-IN")
        r2 = handle(db, user_id=1, transcript="मुझे दूध चाहिए", session_key="diff_user", language_hint="hi-IN")

        # Must not be identical
        self.assertNotEqual(r1["reply"], r2["reply"])
        # Neither should be the generic welcome greeting
        self.assertNotIn("नमस्ते! मैं आपका पर्सनल वॉयस असिस्टेंट", r1["reply"])
        self.assertNotIn("नमस्ते! मैं आपका पर्सनल वॉयस असिस्टेंट", r2["reply"])
        print("  ✓ No repeated welcome messages verified")

    def test_07_multi_turn_ride_context(self):
        """Verifies multi-turn dialogue memory across cab booking."""
        db = next(get_db())
        reset_session("consec_ride")

        # Turn 1: User asks for cab
        t1 = handle(db, user_id=1, transcript="Mujhe cab book karni hai.", session_key="consec_ride", language_hint="hi-IN")
        self.assertEqual(t1["state"], "ask_destination")
        self.assertTrue("destination" in t1["reply"].lower() or "कहाँ" in t1["reply"])

        # Turn 2: User specifies destination
        t2 = handle(db, user_id=1, transcript="Airport", session_key="consec_ride", language_hint="hi-IN")
        self.assertEqual(t2["state"], "confirm_needed")
        self.assertTrue("187" in t2["reply"] or "₹" in t2["reply"])

        # Turn 3: User confirms
        t3 = handle(db, user_id=1, transcript="Haan book kar do", session_key="consec_ride", language_hint="hi-IN")
        self.assertEqual(t3["state"], "confirmed")
        self.assertIn("otp", t3["data"])
        print("  ✓ Multi-turn ride context verified")

    def test_08_multi_turn_grocery_context(self):
        """Verifies multi-turn dialogue memory across grocery shopping."""
        db = next(get_db())
        reset_session("consec_grocery")

        # Turn 1: User asks for milk
        g1 = handle(db, user_id=1, transcript="Mujhe milk chahiye", session_key="consec_grocery", language_hint="hi-IN")
        self.assertEqual(g1["state"], "clarify_brand")
        self.assertTrue("brand" in g1["reply"].lower() or "ब्रांड" in g1["reply"])

        # Turn 2: User specifies brand
        g2 = handle(db, user_id=1, transcript="Amul", session_key="consec_grocery", language_hint="hi-IN")
        self.assertEqual(g2["state"], "clarify_quantity")
        self.assertTrue("quantity" in g2["reply"].lower() or "मात्रा" in g2["reply"])

        # Turn 3: User specifies quantity
        g3 = handle(db, user_id=1, transcript="Ek litre", session_key="consec_grocery", language_hint="hi-IN")
        self.assertEqual(g3["state"], "confirm_needed")

        # Turn 4: User confirms
        g4 = handle(db, user_id=1, transcript="Haan", session_key="consec_grocery", language_hint="hi-IN")
        self.assertEqual(g4["state"], "confirmed")
        self.assertEqual(g4["data"]["type"], "order")
        print("  ✓ Multi-turn grocery context verified")

    def test_09_rejection_cancellation(self):
        db = next(get_db())
        reset_session("cancel_user")
        handle(db, user_id=1, transcript="Mujhe pizza chahiye", session_key="cancel_user", language_hint="hi-IN")
        r = handle(db, user_id=1, transcript="Nahi, cancel kar do", session_key="cancel_user", language_hint="hi-IN")
        self.assertEqual(r["state"], "cancelled")
        self.assertTrue("क्रिया रोक" in r["reply"] or "cancelled" in r["reply"].lower() or "रद्द" in r["reply"])
        print("  ✓ Rejection & action cancellation verified")

    def test_10_multilingual_support(self):
        db = next(get_db())
        r_en = handle(db, user_id=1, transcript="Order a burger from McDonald's", language_hint="en-IN")
        self.assertEqual(r_en["agent"], "FoodAgent")

        r_mr = handle(db, user_id=1, transcript="मला बर्गर ऑर्डर करायचा आहे", language_hint="mr-IN")
        self.assertEqual(r_mr["agent"], "FoodAgent")

        r_gu = handle(db, user_id=1, transcript="મારે બર્ગર મંગાવવું છે", language_hint="gu-IN")
        self.assertEqual(r_gu["agent"], "FoodAgent")
        print("  ✓ Multilingual (Hindi, English, Marathi, Gujarati) verified")

    def test_11_demo_simulation_and_status(self):
        r = self.client.get("/api/demo/status")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["mode"], "DEMO MODE")

        r_sim = self.client.post("/api/demo/simulate_step")
        self.assertEqual(r_sim.status_code, 200)
        print("  ✓ Demo simulation and status verified")

    def test_12_all_html_pages(self):
        pages = ["/", "/dashboard", "/services", "/cart", "/orders", "/rides", "/activity", "/settings"]
        for p in pages:
            res = self.client.get(p)
            self.assertEqual(res.status_code, 200)
        print("  ✓ All HTML dashboard & service pages load (HTTP 200)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
