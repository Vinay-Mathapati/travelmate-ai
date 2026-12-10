from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    preferred_language = Column(String(10), default="en", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    preferences = relationship(
        "UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    trips = relationship("Trip", back_populates="user", cascade="all, delete-orphan")
    budgets = relationship("TravelBudget", back_populates="user", cascade="all, delete-orphan")
    chat_messages = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    home_city = Column(String(120), default="Bengaluru")
    preferred_travel_type = Column(String(50), default="Family")
    interests = Column(JSON, default=list)
    budget_tier = Column(String(30), default="mid")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="preferences")


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    name = Column(String(150), nullable=False, index=True)
    state = Column(String(100), default="Karnataka", nullable=False)
    country = Column(String(100), default="India", nullable=False)
    region_scope = Column(String(30), default="karnataka", nullable=False, index=True)
    location_label = Column(String(180), nullable=False)
    category = Column(String(80), nullable=False)
    tags = Column(JSON, default=list, nullable=False)
    short_description = Column(Text, nullable=False)
    overview = Column(Text, nullable=False)
    history = Column(Text, nullable=False)
    best_time_to_visit = Column(String(120), nullable=False)
    estimated_budget_inr = Column(Integer, nullable=False)
    ideal_days = Column(Integer, default=3, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    image_url = Column(Text, nullable=False)
    gallery_urls = Column(JSON, default=list)
    rating = Column(Float, default=4.7)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    attractions = relationship("Attraction", back_populates="destination", cascade="all, delete-orphan")
    hotels = relationship("Hotel", back_populates="destination", cascade="all, delete-orphan")
    restaurants = relationship("Restaurant", back_populates="destination", cascade="all, delete-orphan")


class Attraction(Base):
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(180), nullable=False)
    category = Column(String(80), nullable=False)
    description = Column(Text, nullable=False)
    visit_duration_hours = Column(Float, default=2.0, nullable=False)
    entry_fee_inr = Column(Integer, default=0, nullable=False)
    best_time_of_day = Column(String(80), default="Morning")
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timings = Column(String(120), default="06:00 AM - 06:00 PM")
    tips = Column(Text, default="")

    destination = relationship("Destination", back_populates="attractions")


class Hotel(Base):
    __tablename__ = "hotels"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(180), nullable=False)
    tier = Column(String(30), default="mid", nullable=False)
    approx_price_per_night_inr = Column(Integer, nullable=False)
    rating = Column(Float, default=4.4)
    amenities = Column(JSON, default=list)
    address = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    note = Column(Text, default="Reference property; verify live availability and rates before booking.")

    destination = relationship("Destination", back_populates="hotels")


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(180), nullable=False)
    cuisine = Column(String(120), nullable=False)
    price_range = Column(String(30), default="Moderate")
    avg_cost_for_two_inr = Column(Integer, default=600, nullable=False)
    specialty_dish = Column(String(150), default="")
    rating = Column(Float, default=4.4)
    address = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    destination = relationship("Destination", back_populates="restaurants")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    starting_location = Column(String(150), nullable=False)
    destination_id = Column(Integer, ForeignKey("destinations.id", ondelete="SET NULL"), nullable=True)
    destination_name = Column(String(150), nullable=False)
    departure_date = Column(String(30), nullable=False)
    return_date = Column(String(30), nullable=False)
    num_days = Column(Integer, nullable=False)
    num_travellers = Column(Integer, default=2, nullable=False)
    total_budget_inr = Column(Integer, nullable=False)
    travel_type = Column(String(50), default="Family", nullable=False)
    interests = Column(JSON, default=list)
    weather_summary = Column(JSON, default=dict)
    route_summary = Column(JSON, default=dict)
    ai_mode = Column(String(50), default="rag_planner")
    share_token = Column(String(64), unique=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="trips")
    itineraries = relationship(
        "Itinerary", back_populates="trip", cascade="all, delete-orphan", order_by="Itinerary.day_number"
    )
    budget = relationship("TravelBudget", back_populates="trip", uselist=False, cascade="all, delete-orphan")


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False)
    day_number = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    places_to_visit = Column(JSON, default=list, nullable=False)
    suggested_visit_duration = Column(String(100), nullable=False)
    estimated_distance_km = Column(Float, default=0.0, nullable=False)
    travel_time_minutes = Column(Integer, default=0, nullable=False)
    suggested_activities = Column(JSON, default=list, nullable=False)
    estimated_expenses_inr = Column(Integer, default=0, nullable=False)
    weather_note = Column(String(255), default="")
    notes = Column(Text, default="")

    trip = relationship("Trip", back_populates="itineraries")


class TravelBudget(Base):
    __tablename__ = "travel_budgets"

    id = Column(Integer, primary_key=True, index=True)
    trip_id = Column(Integer, ForeignKey("trips.id", ondelete="CASCADE"), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    total_budget_inr = Column(Integer, nullable=False)
    transportation_inr = Column(Integer, default=0, nullable=False)
    accommodation_inr = Column(Integer, default=0, nullable=False)
    food_inr = Column(Integer, default=0, nullable=False)
    sightseeing_inr = Column(Integer, default=0, nullable=False)
    other_inr = Column(Integer, default=0, nullable=False)
    total_estimated_inr = Column(Integer, default=0, nullable=False)
    per_person_inr = Column(Integer, default=0, nullable=False)
    remaining_inr = Column(Integer, default=0, nullable=False)
    notes = Column(Text, default="")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    trip = relationship("Trip", back_populates="budget")
    user = relationship("User", back_populates="budgets")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    session_id = Column(String(120), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    language = Column(String(10), default="en", nullable=False)
    message = Column(Text, nullable=False)
    agent_trace = Column(JSON, default=list)
    sources = Column(JSON, default=list)
    preferences_snapshot = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="chat_messages")
