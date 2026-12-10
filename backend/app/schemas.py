from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Auth ---
class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    preferred_language: str = Field(default="en", pattern="^(en|kn|hi)$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    preferred_language: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserPreferenceUpdate(BaseModel):
    home_city: Optional[str] = None
    preferred_travel_type: Optional[str] = None
    interests: Optional[List[str]] = None
    budget_tier: Optional[str] = None


class UserPreferenceOut(BaseModel):
    home_city: str
    preferred_travel_type: str
    interests: List[str]
    budget_tier: str

    model_config = ConfigDict(from_attributes=True)


# --- Destinations & Tourism Entities ---
class AttractionOut(BaseModel):
    id: int
    name: str
    category: str
    description: str
    visit_duration_hours: float
    entry_fee_inr: int
    best_time_of_day: str
    latitude: float
    longitude: float
    timings: str
    tips: str

    model_config = ConfigDict(from_attributes=True)


class HotelOut(BaseModel):
    id: int
    name: str
    tier: str
    approx_price_per_night_inr: int
    rating: float
    amenities: List[str]
    address: str
    latitude: float
    longitude: float
    note: str

    model_config = ConfigDict(from_attributes=True)


class RestaurantOut(BaseModel):
    id: int
    name: str
    cuisine: str
    price_range: str
    avg_cost_for_two_inr: int
    specialty_dish: str
    rating: float
    address: str
    latitude: float
    longitude: float

    model_config = ConfigDict(from_attributes=True)


class DestinationSummaryOut(BaseModel):
    id: int
    slug: str
    name: str
    state: str
    country: str
    region_scope: str
    location_label: str
    category: str
    tags: List[str]
    short_description: str
    best_time_to_visit: str
    estimated_budget_inr: int
    ideal_days: int
    latitude: float
    longitude: float
    image_url: str
    rating: float

    model_config = ConfigDict(from_attributes=True)


class DestinationDetailOut(DestinationSummaryOut):
    overview: str
    history: str
    gallery_urls: List[str]
    attractions: List[AttractionOut] = []
    hotels: List[HotelOut] = []
    restaurants: List[RestaurantOut] = []


# --- Planner & Itineraries ---
class ItineraryPlace(BaseModel):
    name: str
    duration_hours: float = 2.0
    category: str = "Sightseeing"
    lat: Optional[float] = None
    lng: Optional[float] = None
    entry_fee_inr: int = 0
    notes: str = ""


class ItineraryDaySchema(BaseModel):
    id: Optional[int] = None
    day_number: int
    title: str
    places_to_visit: List[Dict[str, Any]]
    suggested_visit_duration: str
    estimated_distance_km: float
    travel_time_minutes: int
    suggested_activities: List[str]
    estimated_expenses_inr: int
    weather_note: str = ""
    notes: str = ""

    model_config = ConfigDict(from_attributes=True)


class TravelBudgetSchema(BaseModel):
    total_budget_inr: int
    transportation_inr: int
    accommodation_inr: int
    food_inr: int
    sightseeing_inr: int
    other_inr: int
    total_estimated_inr: int
    per_person_inr: int
    remaining_inr: int
    notes: str = ""

    model_config = ConfigDict(from_attributes=True)


class TripGenerateRequest(BaseModel):
    starting_location: str = Field(..., min_length=2, max_length=150)
    destination: str = Field(..., min_length=2, max_length=150)
    departure_date: str
    return_date: str
    num_travellers: int = Field(default=2, ge=1, le=30)
    total_budget_inr: int = Field(..., ge=1000, le=5000000)
    travel_type: str = Field(default="Family")
    interests: List[str] = Field(default_factory=lambda: ["Nature", "Culture"])
    save_trip: bool = False


class TripSaveRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    starting_location: str
    destination_id: Optional[int] = None
    destination_name: str
    departure_date: str
    return_date: str
    num_days: int
    num_travellers: int
    total_budget_inr: int
    travel_type: str
    interests: List[str] = []
    weather_summary: Dict[str, Any] = {}
    route_summary: Dict[str, Any] = {}
    ai_mode: str = "rag_planner"
    itinerary_days: List[ItineraryDaySchema]
    budget: TravelBudgetSchema


class TripUpdateRequest(BaseModel):
    title: Optional[str] = None
    total_budget_inr: Optional[int] = None
    num_travellers: Optional[int] = None
    travel_type: Optional[str] = None
    interests: Optional[List[str]] = None
    itinerary_days: Optional[List[ItineraryDaySchema]] = None
    budget: Optional[TravelBudgetSchema] = None


class TripOut(BaseModel):
    id: int
    user_id: int
    title: str
    starting_location: str
    destination_id: Optional[int]
    destination_name: str
    departure_date: str
    return_date: str
    num_days: int
    num_travellers: int
    total_budget_inr: int
    travel_type: str
    interests: List[str]
    weather_summary: Dict[str, Any]
    route_summary: Dict[str, Any]
    ai_mode: str
    share_token: str
    created_at: datetime
    updated_at: datetime
    itineraries: List[ItineraryDaySchema] = []
    budget: Optional[TravelBudgetSchema] = None

    model_config = ConfigDict(from_attributes=True)


# --- Budget Optimizer ---
class BudgetOptimizeRequest(BaseModel):
    destination: str
    starting_location: str = "Bengaluru"
    num_days: int = Field(default=3, ge=1, le=14)
    num_travellers: int = Field(default=2, ge=1, le=30)
    total_budget_inr: int = Field(..., ge=1000, le=5000000)
    travel_type: str = "Family"
    interests: List[str] = Field(default_factory=lambda: ["Nature", "Culture"])
    custom_allocations: Optional[Dict[str, int]] = None


# --- Chat ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(..., min_length=3, max_length=120)
    language: str = Field(default="en", pattern="^(en|kn|hi)$")


class ChatMessageOut(BaseModel):
    id: Optional[int] = None
    session_id: str
    role: str
    language: str
    message: str
    agent_trace: List[Dict[str, Any]] = []
    sources: List[Dict[str, Any]] = []
    preferences_snapshot: Dict[str, Any] = {}
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- Routes & Maps ---
class RouteWaypointsRequest(BaseModel):
    waypoints: List[Dict[str, Any]]  # [{name, lat, lng}]
