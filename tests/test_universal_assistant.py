"""
Comprehensive Automated Test Suite for Arthiq Universal Voice-First AI Assistant.
Tests Multilingual Intent Classification, Multi-Turn Context, and No-Repeated-Welcome Bug Fixes.
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app
from db.session import get_db, engine
from db.models import Base, Product, ServiceProvider
from db.seed import seed
from tools.cart_tools import add_to_cart, clear_cart
from agent.memory import reset_session
from agent.pipeline import handle

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(engine)
    seed()
    reset_session("user_1")
    reset_session("test_user")
    yield


def test_01_seed_and_providers():
    db = next(get_db())
    providers = db.query(ServiceProvider).all()
    assert len(providers) >= 8
    codes = {p.code for p in providers}
    assert {"swiggy", "zomato", "blinkit", "zepto", "ola", "uber", "rapido"}.issubset(codes)


def test_02_products_catalog():
    r = client.get("/api/services/products")
    assert r.status_code == 200
    products = r.json()
    assert len(products) > 0


def test_03_price_comparison():
    r = client.get("/api/services/compare/grocery?q=milk")
    assert r.status_code == 200
    assert len(r.json()) > 0


def test_04_cart_operations():
    db = next(get_db())
    clear_cart(db, user_id=1)
    product = db.query(Product).filter(Product.name.ilike("%burger%")).first()
    assert product is not None
    cart = add_to_cart(db, user_id=1, product_id=product.id, quantity=2)
    assert cart["item_count"] == 2


def test_05_hindi_hinglish_user_intent_matrix():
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
        assert res["intent"] == exp_intent
        assert res["intent"] != "GENERAL_QUERY"
        assert res["agent"] == exp_agent


def test_06_no_repeated_welcome_message():
    db = next(get_db())
    reset_session("diff_user")

    r1 = handle(db, user_id=1, transcript="मुझे कैब बुक करनी है", session_key="diff_user", language_hint="hi-IN")
    r2 = handle(db, user_id=1, transcript="मुझे दूध चाहिए", session_key="diff_user", language_hint="hi-IN")

    assert r1["reply"] != r2["reply"]
    assert "नमस्ते! मैं आपका पर्सनल वॉयस असिस्टेंट" not in r1["reply"]
    assert "नमस्ते! मैं आपका पर्सनल वॉयस असिस्टेंट" not in r2["reply"]


def test_07_multi_turn_ride_context():
    db = next(get_db())
    reset_session("consec_ride")

    t1 = handle(db, user_id=1, transcript="Mujhe cab book karni hai.", session_key="consec_ride", language_hint="hi-IN")
    assert t1["state"] == "ask_destination"

    t2 = handle(db, user_id=1, transcript="Airport", session_key="consec_ride", language_hint="hi-IN")
    assert t2["state"] == "confirm_needed"

    t3 = handle(db, user_id=1, transcript="Haan book kar do", session_key="consec_ride", language_hint="hi-IN")
    assert t3["state"] == "confirmed"
    assert "otp" in t3["data"]


def test_08_multi_turn_grocery_context():
    db = next(get_db())
    reset_session("consec_grocery")

    g1 = handle(db, user_id=1, transcript="Mujhe milk chahiye", session_key="consec_grocery", language_hint="hi-IN")
    assert g1["state"] == "clarify_brand"

    g2 = handle(db, user_id=1, transcript="Amul", session_key="consec_grocery", language_hint="hi-IN")
    assert g2["state"] == "clarify_quantity"

    g3 = handle(db, user_id=1, transcript="Ek litre", session_key="consec_grocery", language_hint="hi-IN")
    assert g3["state"] == "confirm_needed"

    g4 = handle(db, user_id=1, transcript="Haan", session_key="consec_grocery", language_hint="hi-IN")
    assert g4["state"] == "confirmed"


def test_09_rejection_cancellation():
    db = next(get_db())
    reset_session("cancel_user")
    handle(db, user_id=1, transcript="Mujhe pizza chahiye", session_key="cancel_user", language_hint="hi-IN")
    r = handle(db, user_id=1, transcript="Nahi, cancel kar do", session_key="cancel_user", language_hint="hi-IN")
    assert r["state"] == "cancelled"


def test_10_multilingual_support():
    db = next(get_db())
    r_en = handle(db, user_id=1, transcript="Order a burger from McDonald's", language_hint="en-IN")
    assert r_en["agent"] == "FoodAgent"

    r_mr = handle(db, user_id=1, transcript="मला बर्गर ऑर्डर करायचा आहे", language_hint="mr-IN")
    assert r_mr["agent"] == "FoodAgent"

    r_gu = handle(db, user_id=1, transcript="મારે બર્ગર મંગાવવું છે", language_hint="gu-IN")
    assert r_gu["agent"] == "FoodAgent"


def test_11_demo_simulation_and_status():
    r = client.get("/api/demo/status")
    assert r.status_code == 200
    assert r.json()["mode"] == "DEMO MODE"


def test_12_all_html_pages():
    pages = ["/", "/dashboard", "/services", "/cart", "/orders", "/rides", "/activity", "/settings"]
    for p in pages:
        res = client.get(p)
        assert res.status_code == 200
