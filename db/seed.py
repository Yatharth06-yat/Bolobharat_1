"""
Seed realistic demo data for the Universal Voice Assistant.
"""
from datetime import datetime, timedelta
from db.session import get_db, init_db, engine
from db.models import (
    Base, User, UserPreference, Address, ServiceProvider,
    Product, ShoppingCart, CartItem, Order, OrderItem,
    RideBooking, Payment, ActivityLog
)


def seed():
    Base.metadata.create_all(engine)
    db = next(get_db())

    # Check if already seeded
    if db.query(User).first():
        print("Database already has data. Skipping seed.")
        return

    # 1. Primary Demo User
    user = User(
        id=1,
        name="Aryan Gupta",
        phone="+91 98260 12345",
        email="aryan.gupta@example.com",
        preferred_language="hi-IN"
    )
    db.add(user)
    db.flush()

    # User Preferences
    pref = UserPreference(
        user_id=user.id,
        dietary_pref="all",
        spice_level="medium",
        favorite_cuisines=["North Indian", "Italian", "Fast Food"],
        ride_preference="cheapest",
        auto_confirm_small_orders=False
    )
    db.add(pref)

    # Addresses
    addr_home = Address(
        user_id=user.id,
        label="Home",
        address_line="Flat 402, Shanti Heights, Scheme 54",
        locality="Vijay Nagar",
        city="Indore",
        pincode="452010",
        is_default=True,
        lat=22.7533,
        lng=75.8937
    )
    addr_work = Address(
        user_id=user.id,
        label="Office",
        address_line="TCS IT Park, Super Corridor Road",
        locality="Super Corridor",
        city="Indore",
        pincode="452005",
        is_default=False,
        lat=22.7785,
        lng=75.8234
    )
    db.add_all([addr_home, addr_work])
    db.flush()

    # 2. Service Providers
    providers = [
        ServiceProvider(
            id=1,
            name="Swiggy",
            code="swiggy",
            category="food",
            logo_icon="🍔",
            rating=4.6,
            is_active=True,
            mode="DEMO",
            official_url="https://www.swiggy.com",
            description="Lightning-fast food delivery from top restaurants"
        ),
        ServiceProvider(
            id=2,
            name="Zomato",
            code="zomato",
            category="food",
            logo_icon="🍕",
            rating=4.5,
            is_active=True,
            mode="DEMO",
            official_url="https://www.zomato.com",
            description="Discover great dining and delivery in your city"
        ),
        ServiceProvider(
            id=3,
            name="Blinkit",
            code="blinkit",
            category="grocery",
            logo_icon="⚡",
            rating=4.8,
            is_active=True,
            mode="DEMO",
            official_url="https://blinkit.com",
            description="Groceries delivered in 10 minutes"
        ),
        ServiceProvider(
            id=4,
            name="Zepto",
            code="zepto",
            category="grocery",
            logo_icon="🥦",
            rating=4.7,
            is_active=True,
            mode="DEMO",
            official_url="https://www.zeptonow.com",
            description="Fresh fruits, vegetables and instant essentials"
        ),
        ServiceProvider(
            id=5,
            name="Swiggy Instamart",
            code="instamart",
            category="grocery",
            logo_icon="🛍️",
            rating=4.6,
            is_active=True,
            mode="DEMO",
            official_url="https://www.swiggy.com/instamart",
            description="Instant daily grocery essentials"
        ),
        ServiceProvider(
            id=6,
            name="Ola Cabs",
            code="ola",
            category="ride",
            logo_icon="🚖",
            rating=4.4,
            is_active=True,
            mode="DEMO",
            official_url="https://www.olacabs.com",
            description="City cabs, autos, and outstation rides"
        ),
        ServiceProvider(
            id=7,
            name="Uber",
            code="uber",
            category="ride",
            logo_icon="🚗",
            rating=4.6,
            is_active=True,
            mode="DEMO",
            official_url="https://www.uber.com/in/en/",
            description="Always the ride you want, right at your doorstep"
        ),
        ServiceProvider(
            id=8,
            name="Rapido",
            code="rapido",
            category="ride",
            logo_icon="🛵",
            rating=4.5,
            is_active=True,
            mode="DEMO",
            official_url="https://www.rapido.bike",
            description="India's largest bike taxi and quick auto service"
        ),
    ]
    db.add_all(providers)
    db.flush()

    # 3. Products & Menu Catalog
    products = [
        # Swiggy Food
        Product(
            provider_id=1,
            store_name="McDonald's",
            name="McVeggie Burger",
            description="Crispy patty made of peas, carrots and potatoes with signature mayo",
            category="food",
            subcategory="Burgers",
            brand="McDonald's",
            price=149.0,
            original_price=179.0,
            unit="1 burger",
            in_stock=True,
            image_url="/static/img/burger.jpg",
            rating=4.5,
            is_veg=True,
            preparation_time_mins=20
        ),
        Product(
            provider_id=1,
            store_name="McDonald's",
            name="Cold Coffee",
            description="Rich, refreshing chilled brewed coffee with thick cream",
            category="food",
            subcategory="Beverages",
            brand="McDonald's",
            price=100.0,
            original_price=120.0,
            unit="300 ml",
            in_stock=True,
            image_url="/static/img/coffee.jpg",
            rating=4.4,
            is_veg=True,
            preparation_time_mins=15
        ),
        Product(
            provider_id=1,
            store_name="Domino's Pizza",
            name="Farmhouse Pizza (Medium)",
            description="Delightful combination of onion, capsicum, tomato and grilled mushroom",
            category="food",
            subcategory="Pizza",
            brand="Domino's",
            price=399.0,
            original_price=459.0,
            unit="Medium (6 slices)",
            in_stock=True,
            image_url="/static/img/pizza.jpg",
            rating=4.7,
            is_veg=True,
            preparation_time_mins=30
        ),
        Product(
            provider_id=1,
            store_name="Domino's Pizza",
            name="Margherita Pizza (Regular)",
            description="Classic cheese pizza with 100% real mozzarella cheese",
            category="food",
            subcategory="Pizza",
            brand="Domino's",
            price=199.0,
            original_price=239.0,
            unit="Regular (4 slices)",
            in_stock=True,
            image_url="/static/img/margherita.jpg",
            rating=4.6,
            is_veg=True,
            preparation_time_mins=25
        ),
        # Zomato Food
        Product(
            provider_id=2,
            store_name="Behrouz Biryani",
            name="Subz-e-Biryani",
            description="Royal assortment of spiced vegetables layered with fragrant saffron rice",
            category="food",
            subcategory="Biryani",
            brand="Behrouz",
            price=349.0,
            original_price=399.0,
            unit="Serves 1-2",
            in_stock=True,
            image_url="/static/img/biryani.jpg",
            rating=4.6,
            is_veg=True,
            preparation_time_mins=35
        ),
        Product(
            provider_id=2,
            store_name="Haldiram's",
            name="Special Chhole Bhature",
            description="Puffy fried bhature served with rich Punjabi chhole and spicy pickle",
            category="food",
            subcategory="North Indian",
            brand="Haldiram's",
            price=180.0,
            original_price=210.0,
            unit="2 bhature + chhole",
            in_stock=True,
            image_url="/static/img/chhole.jpg",
            rating=4.8,
            is_veg=True,
            preparation_time_mins=20
        ),
        # Blinkit Groceries
        Product(
            provider_id=3,
            store_name="Blinkit Store",
            name="Amul Taaza Toned Milk",
            description="Fresh pasteurised toned milk with 3.0% fat content",
            category="grocery",
            subcategory="Dairy",
            brand="Amul",
            price=54.0,
            original_price=54.0,
            unit="1 Litre Pouch",
            in_stock=True,
            image_url="/static/img/milk.jpg",
            rating=4.9,
            is_veg=True,
            preparation_time_mins=10
        ),
        Product(
            provider_id=3,
            store_name="Blinkit Store",
            name="Harvest Gold White Bread",
            description="Soft, nutritious sliced white sandwich bread",
            category="grocery",
            subcategory="Bakery",
            brand="Harvest Gold",
            price=45.0,
            original_price=45.0,
            unit="400 g",
            in_stock=True,
            image_url="/static/img/bread.jpg",
            rating=4.8,
            is_veg=True,
            preparation_time_mins=10
        ),
        Product(
            provider_id=3,
            store_name="Blinkit Store",
            name="Farm Fresh White Eggs",
            description="Hygienically packed protein-rich table eggs",
            category="grocery",
            subcategory="Dairy & Eggs",
            brand="Eggoz",
            price=86.0,
            original_price=95.0,
            unit="6 Pieces Pack",
            in_stock=True,
            image_url="/static/img/eggs.jpg",
            rating=4.7,
            is_veg=False,
            preparation_time_mins=10
        ),
        Product(
            provider_id=3,
            store_name="Blinkit Store",
            name="Amul Butter Pasteurized",
            description="Delicious creamy salted butter made from pure milk",
            category="grocery",
            subcategory="Dairy",
            brand="Amul",
            price=58.0,
            original_price=60.0,
            unit="100 g",
            in_stock=True,
            image_url="/static/img/butter.jpg",
            rating=4.9,
            is_veg=True,
            preparation_time_mins=10
        ),
        # Zepto Groceries
        Product(
            provider_id=4,
            store_name="Zepto Darkstore",
            name="Aashirvaad Shudh Chakki Atta",
            description="100% whole wheat atta with 0% maida",
            category="grocery",
            subcategory="Staples",
            brand="Aashirvaad",
            price=245.0,
            original_price=275.0,
            unit="5 kg Bag",
            in_stock=True,
            image_url="/static/img/atta.jpg",
            rating=4.8,
            is_veg=True,
            preparation_time_mins=10
        ),
        Product(
            provider_id=4,
            store_name="Zepto Darkstore",
            name="Tata Salt Iodized",
            description="Desh Ka Namak - vacuum evaporated iodized salt",
            category="grocery",
            subcategory="Staples",
            brand="Tata",
            price=28.0,
            original_price=30.0,
            unit="1 kg Pouch",
            in_stock=True,
            image_url="/static/img/salt.jpg",
            rating=4.9,
            is_veg=True,
            preparation_time_mins=10
        ),
        Product(
            provider_id=4,
            store_name="Zepto Darkstore",
            name="Maggi 2-Minute Masala Noodles",
            description="Classic favorite masala instant noodles pack of 4",
            category="grocery",
            subcategory="Snacks",
            brand="Nestle Maggi",
            price=56.0,
            original_price=60.0,
            unit="4 x 70 g",
            in_stock=True,
            image_url="/static/img/maggi.jpg",
            rating=4.8,
            is_veg=True,
            preparation_time_mins=10
        )
    ]
    db.add_all(products)
    db.flush()

    # 4. Sample Order History
    sample_order = Order(
        order_number="ORD-SWG-8921",
        user_id=user.id,
        provider_id=1,
        status="DELIVERED",
        subtotal=249.0,
        delivery_fee=25.0,
        taxes=12.45,
        discount=0.0,
        total_amount=286.45,
        delivery_address="Flat 402, Shanti Heights, Vijay Nagar, Indore",
        items_summary="1x McVeggie Burger, 1x Cold Coffee",
        payment_method="Paytm UPI",
        is_demo=True,
        estimated_delivery_at=datetime.now() - timedelta(hours=2),
        created_at=datetime.now() - timedelta(hours=3)
    )
    db.add(sample_order)
    db.flush()

    order_item1 = OrderItem(
        order_id=sample_order.id,
        product_id=1,
        product_name="McVeggie Burger",
        quantity=1,
        unit_price=149.0,
        total_price=149.0
    )
    order_item2 = OrderItem(
        order_id=sample_order.id,
        product_id=2,
        product_name="Cold Coffee",
        quantity=1,
        unit_price=100.0,
        total_price=100.0
    )
    db.add_all([order_item1, order_item2])

    # 5. Sample Ride History
    sample_ride = RideBooking(
        booking_number="RIDE-UBR-4412",
        user_id=user.id,
        provider_id=7,
        ride_category="Uber Go",
        pickup_location="Vijay Nagar, Indore",
        destination_location="Super Corridor, Indore",
        estimated_fare=220.0,
        actual_fare=220.0,
        status="COMPLETED",
        driver_name="Sunil Verma",
        driver_phone="+91 97555 12890",
        vehicle_model="Hyundai Aura (White)",
        vehicle_number="MP 09 CZ 8821",
        otp="5192",
        estimated_arrival_mins=5,
        is_demo=True,
        created_at=datetime.now() - timedelta(days=1)
    )
    db.add(sample_ride)

    # 6. Sample Activity Logs
    act1 = ActivityLog(
        user_id=user.id,
        action_type="VOICE_COMMAND",
        description="User asked: 'McDonald's se burger aur cold coffee order karo'",
        metadata_json={"intent": "ORDER_FOOD", "provider": "swiggy"}
    )
    act2 = ActivityLog(
        user_id=user.id,
        action_type="ORDER_PLACED",
        description="Placed order ORD-SWG-8921 on Swiggy for ₹286.45",
        metadata_json={"order_id": sample_order.id}
    )
    db.add_all([act1, act2])

    db.commit()
    print("Database successfully seeded with realistic Universal Voice Assistant data!")


if __name__ == "__main__":
    seed()
