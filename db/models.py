from datetime import datetime
from typing import Optional, List
from sqlalchemy import String, Integer, Float, Boolean, JSON, ForeignKey, Text, Index, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), default="User")
    phone: Mapped[Optional[str]] = mapped_column(String(20), default=None)
    email: Mapped[Optional[str]] = mapped_column(String(100), default=None)
    password_hash: Mapped[str] = mapped_column(String(100), default="demo123")
    role: Mapped[str] = mapped_column(String(20), default="user")  # "user" | "admin"
    preferred_language: Mapped[str] = mapped_column(String(10), default="hi-IN")
    current_lat: Mapped[Optional[float]] = mapped_column(Float, default=22.7533)
    current_lng: Mapped[Optional[float]] = mapped_column(Float, default=75.8937)
    current_location_name: Mapped[str] = mapped_column(String(255), default="Vijay Nagar, Indore")
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    addresses: Mapped[List["Address"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    orders: Mapped[List["Order"]] = relationship(back_populates="user")
    rides: Mapped[List["RideBooking"]] = relationship(back_populates="user")
    preferences: Mapped[Optional["UserPreference"]] = relationship(back_populates="user", uselist=False)


class UserPreference(Base):
    __tablename__ = "user_preferences"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    dietary_pref: Mapped[str] = mapped_column(String(20), default="all")  # veg | nonveg | egg | all
    spice_level: Mapped[str] = mapped_column(String(20), default="medium")  # low | medium | high
    favorite_cuisines: Mapped[list] = mapped_column(JSON, default=list)
    ride_preference: Mapped[str] = mapped_column(String(20), default="cheapest")  # cheapest | fastest | comfort
    auto_confirm_small_orders: Mapped[bool] = mapped_column(default=False)

    user: Mapped["User"] = relationship(back_populates="preferences")


class Address(Base):
    __tablename__ = "addresses"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    label: Mapped[str] = mapped_column(String(50), default="Home")  # Home | Office | Other
    address_line: Mapped[str] = mapped_column(String(255))
    locality: Mapped[str] = mapped_column(String(100))
    city: Mapped[str] = mapped_column(String(50), default="Indore")
    pincode: Mapped[str] = mapped_column(String(10), default="452001")
    is_default: Mapped[bool] = mapped_column(default=True)
    lat: Mapped[Optional[float]] = mapped_column(default=None)
    lng: Mapped[Optional[float]] = mapped_column(default=None)

    user: Mapped["User"] = relationship(back_populates="addresses")


class ServiceProvider(Base):
    __tablename__ = "service_providers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    code: Mapped[str] = mapped_column(String(50), unique=True)  # swiggy | zomato | blinkit | zepto | instamart | ola | uber | rapido
    category: Mapped[str] = mapped_column(String(50))  # food | grocery | ride | shopping
    logo_icon: Mapped[str] = mapped_column(String(50), default="🛍️")
    rating: Mapped[float] = mapped_column(default=4.5)
    is_active: Mapped[bool] = mapped_column(default=True)
    mode: Mapped[str] = mapped_column(String(20), default="DEMO")  # REAL | DEMO | UNAVAILABLE
    official_url: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(String(255), default="")

    products: Mapped[List["Product"]] = relationship(back_populates="provider")


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("service_providers.id"))
    store_name: Mapped[str] = mapped_column(String(100), default="Partner Store")
    name: Mapped[str] = mapped_column(String(150))
    description: Mapped[Optional[str]] = mapped_column(Text, default=None)
    category: Mapped[str] = mapped_column(String(50))  # food | grocery | electronics | medicine
    subcategory: Mapped[Optional[str]] = mapped_column(String(50), default=None)
    brand: Mapped[Optional[str]] = mapped_column(String(100), default=None)
    price: Mapped[float] = mapped_column(Float)
    original_price: Mapped[Optional[float]] = mapped_column(Float, default=None)
    unit: Mapped[str] = mapped_column(String(30), default="piece")  # 1 packet | 500g | 1 plate
    in_stock: Mapped[bool] = mapped_column(default=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(255), default=None)
    rating: Mapped[float] = mapped_column(default=4.3)
    is_veg: Mapped[bool] = mapped_column(default=True)
    preparation_time_mins: Mapped[int] = mapped_column(default=25)

    provider: Mapped["ServiceProvider"] = relationship(back_populates="products")


class ShoppingCart(Base):
    __tablename__ = "shopping_carts"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    provider_id: Mapped[int] = mapped_column(ForeignKey("service_providers.id"))
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now, onupdate=datetime.now)

    provider: Mapped["ServiceProvider"] = relationship()
    items: Mapped[List["CartItem"]] = relationship(back_populates="cart", cascade="all, delete-orphan")


class CartItem(Base):
    __tablename__ = "cart_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    cart_id: Mapped[int] = mapped_column(ForeignKey("shopping_carts.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    quantity: Mapped[int] = mapped_column(default=1)
    unit_price: Mapped[float] = mapped_column(Float)
    instructions: Mapped[Optional[str]] = mapped_column(String(255), default=None)

    cart: Mapped["ShoppingCart"] = relationship(back_populates="items")
    product: Mapped["Product"] = relationship()


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(String(32), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    provider_id: Mapped[int] = mapped_column(ForeignKey("service_providers.id"))
    status: Mapped[str] = mapped_column(String(30), default="PLACED")  # PLACED | CONFIRMED | PREPARING | OUT_FOR_DELIVERY | DELIVERED | CANCELLED
    subtotal: Mapped[float] = mapped_column(Float)
    delivery_fee: Mapped[float] = mapped_column(Float, default=30.0)
    taxes: Mapped[float] = mapped_column(Float, default=15.0)
    discount: Mapped[float] = mapped_column(Float, default=0.0)
    total_amount: Mapped[float] = mapped_column(Float)
    delivery_address: Mapped[str] = mapped_column(String(255))
    items_summary: Mapped[str] = mapped_column(String(255))
    payment_method: Mapped[str] = mapped_column(String(30), default="Paytm UPI")
    is_demo: Mapped[bool] = mapped_column(default=True)
    estimated_delivery_at: Mapped[Optional[datetime]] = mapped_column(default=None)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    user: Mapped["User"] = relationship(back_populates="orders")
    provider: Mapped["ServiceProvider"] = relationship()
    items: Mapped[List["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    product_name: Mapped[str] = mapped_column(String(150))
    quantity: Mapped[int] = mapped_column(default=1)
    unit_price: Mapped[float] = mapped_column(Float)
    total_price: Mapped[float] = mapped_column(Float)

    order: Mapped["Order"] = relationship(back_populates="items")


class RideBooking(Base):
    __tablename__ = "ride_bookings"
    id: Mapped[int] = mapped_column(primary_key=True)
    booking_number: Mapped[str] = mapped_column(String(32), unique=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    provider_id: Mapped[int] = mapped_column(ForeignKey("service_providers.id"))
    ride_category: Mapped[str] = mapped_column(String(50), default="Mini")  # Auto | Bike | Mini | Sedan | Prime
    pickup_location: Mapped[str] = mapped_column(String(255))
    destination_location: Mapped[str] = mapped_column(String(255))
    estimated_fare: Mapped[float] = mapped_column(Float)
    actual_fare: Mapped[Optional[float]] = mapped_column(Float, default=None)
    status: Mapped[str] = mapped_column(String(30), default="CONFIRMED")  # SEARCHING | CONFIRMED | DRIVER_ASSIGNED | ARRIVING | IN_TRIP | COMPLETED | CANCELLED
    driver_name: Mapped[str] = mapped_column(String(100), default="Rajesh Sharma")
    driver_phone: Mapped[str] = mapped_column(String(20), default="+91 98765 43210")
    vehicle_model: Mapped[str] = mapped_column(String(100), default="Maruti WagonR")
    vehicle_number: Mapped[str] = mapped_column(String(20), default="MP 09 AB 1234")
    otp: Mapped[str] = mapped_column(String(6), default="4821")
    estimated_arrival_mins: Mapped[int] = mapped_column(default=4)
    is_demo: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    user: Mapped["User"] = relationship(back_populates="rides")
    provider: Mapped["ServiceProvider"] = relationship()


class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    order_id: Mapped[Optional[int]] = mapped_column(ForeignKey("orders.id"), default=None)
    ride_id: Mapped[Optional[int]] = mapped_column(ForeignKey("ride_bookings.id"), default=None)
    amount: Mapped[float] = mapped_column(Float)
    method: Mapped[str] = mapped_column(String(50), default="Paytm UPI")
    status: Mapped[str] = mapped_column(String(20), default="SUCCESS")  # PENDING | SUCCESS | FAILED
    gateway_ref: Mapped[str] = mapped_column(String(64), unique=True)
    is_demo: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)


class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), default=1)
    session_token: Mapped[str] = mapped_column(String(64), index=True)
    active_service: Mapped[Optional[str]] = mapped_column(String(50), default=None)  # food | grocery | ride | general
    context_data: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now, onupdate=datetime.now)

    messages: Mapped[List["Message"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"))
    role: Mapped[str] = mapped_column(String(20))  # user | assistant | system
    content: Mapped[str] = mapped_column(Text)
    audio_b64: Mapped[Optional[str]] = mapped_column(Text, default=None)
    detected_language: Mapped[str] = mapped_column(String(10), default="hi-IN")
    intent: Mapped[Optional[str]] = mapped_column(String(50), default=None)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")


class IntegrationLog(Base):
    __tablename__ = "integration_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    provider_code: Mapped[str] = mapped_column(String(50))
    endpoint: Mapped[str] = mapped_column(String(100))
    request_summary: Mapped[str] = mapped_column(String(255))
    response_status: Mapped[int] = mapped_column(default=200)
    mode: Mapped[str] = mapped_column(String(20), default="DEMO")
    latency_ms: Mapped[int] = mapped_column(default=45)
    timestamp: Mapped[datetime] = mapped_column(default=datetime.now)


class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), default=1)
    action_type: Mapped[str] = mapped_column(String(50))  # VOICE_COMMAND | CART_ADD | ORDER_PLACED | RIDE_BOOKED | CANCELLED
    description: Mapped[str] = mapped_column(String(255))
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(default=datetime.now)
