-- TravelMate AI PostgreSQL Schema
-- Supports Karnataka tourism initially and scales to pan-India & international destinations.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    preferred_language VARCHAR(10) NOT NULL DEFAULT 'en',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_preferences (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    home_city VARCHAR(120) DEFAULT 'Bengaluru',
    preferred_travel_type VARCHAR(50) DEFAULT 'Family',
    interests JSONB DEFAULT '["Nature", "Culture"]'::jsonb,
    budget_tier VARCHAR(30) DEFAULT 'mid',
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS destinations (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(120) UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    state VARCHAR(100) NOT NULL DEFAULT 'Karnataka',
    country VARCHAR(100) NOT NULL DEFAULT 'India',
    region_scope VARCHAR(30) NOT NULL DEFAULT 'karnataka',
    location_label VARCHAR(180) NOT NULL,
    category VARCHAR(80) NOT NULL,
    tags JSONB NOT NULL DEFAULT '[]'::jsonb,
    short_description TEXT NOT NULL,
    overview TEXT NOT NULL,
    history TEXT NOT NULL,
    best_time_to_visit VARCHAR(120) NOT NULL,
    estimated_budget_inr INTEGER NOT NULL,
    ideal_days INTEGER NOT NULL DEFAULT 3,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    image_url TEXT NOT NULL,
    gallery_urls JSONB DEFAULT '[]'::jsonb,
    rating DOUBLE PRECISION DEFAULT 4.7,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attractions (
    id SERIAL PRIMARY KEY,
    destination_id INTEGER NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
    name VARCHAR(180) NOT NULL,
    category VARCHAR(80) NOT NULL,
    description TEXT NOT NULL,
    visit_duration_hours DOUBLE PRECISION NOT NULL DEFAULT 2.0,
    entry_fee_inr INTEGER NOT NULL DEFAULT 0,
    best_time_of_day VARCHAR(80) DEFAULT 'Morning',
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    timings VARCHAR(120) DEFAULT '06:00 AM - 06:00 PM',
    tips TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS hotels (
    id SERIAL PRIMARY KEY,
    destination_id INTEGER NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
    name VARCHAR(180) NOT NULL,
    tier VARCHAR(30) NOT NULL DEFAULT 'mid',
    approx_price_per_night_inr INTEGER NOT NULL,
    rating DOUBLE PRECISION DEFAULT 4.4,
    amenities JSONB DEFAULT '[]'::jsonb,
    address VARCHAR(255) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    note TEXT DEFAULT 'Reference property; verify live availability and rates before booking.'
);

CREATE TABLE IF NOT EXISTS restaurants (
    id SERIAL PRIMARY KEY,
    destination_id INTEGER NOT NULL REFERENCES destinations(id) ON DELETE CASCADE,
    name VARCHAR(180) NOT NULL,
    cuisine VARCHAR(120) NOT NULL,
    price_range VARCHAR(30) DEFAULT 'Moderate',
    avg_cost_for_two_inr INTEGER NOT NULL DEFAULT 600,
    specialty_dish VARCHAR(150) DEFAULT '',
    rating DOUBLE PRECISION DEFAULT 4.4,
    address VARCHAR(255) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS trips (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    starting_location VARCHAR(150) NOT NULL,
    destination_id INTEGER REFERENCES destinations(id) ON DELETE SET NULL,
    destination_name VARCHAR(150) NOT NULL,
    departure_date VARCHAR(30) NOT NULL,
    return_date VARCHAR(30) NOT NULL,
    num_days INTEGER NOT NULL,
    num_travellers INTEGER NOT NULL DEFAULT 2,
    total_budget_inr INTEGER NOT NULL,
    travel_type VARCHAR(50) NOT NULL DEFAULT 'Family',
    interests JSONB DEFAULT '[]'::jsonb,
    weather_summary JSONB DEFAULT '{}'::jsonb,
    route_summary JSONB DEFAULT '{}'::jsonb,
    ai_mode VARCHAR(50) DEFAULT 'rag_planner',
    share_token VARCHAR(64) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS itineraries (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    day_number INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    places_to_visit JSONB NOT NULL DEFAULT '[]'::jsonb,
    suggested_visit_duration VARCHAR(100) NOT NULL,
    estimated_distance_km DOUBLE PRECISION NOT NULL DEFAULT 0,
    travel_time_minutes INTEGER NOT NULL DEFAULT 0,
    suggested_activities JSONB NOT NULL DEFAULT '[]'::jsonb,
    estimated_expenses_inr INTEGER NOT NULL DEFAULT 0,
    weather_note VARCHAR(255) DEFAULT '',
    notes TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS travel_budgets (
    id SERIAL PRIMARY KEY,
    trip_id INTEGER UNIQUE NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    total_budget_inr INTEGER NOT NULL,
    transportation_inr INTEGER NOT NULL DEFAULT 0,
    accommodation_inr INTEGER NOT NULL DEFAULT 0,
    food_inr INTEGER NOT NULL DEFAULT 0,
    sightseeing_inr INTEGER NOT NULL DEFAULT 0,
    other_inr INTEGER NOT NULL DEFAULT 0,
    total_estimated_inr INTEGER NOT NULL DEFAULT 0,
    per_person_inr INTEGER NOT NULL DEFAULT 0,
    remaining_inr INTEGER NOT NULL DEFAULT 0,
    notes TEXT DEFAULT '',
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    session_id VARCHAR(120) NOT NULL,
    role VARCHAR(20) NOT NULL,
    language VARCHAR(10) NOT NULL DEFAULT 'en',
    message TEXT NOT NULL,
    agent_trace JSONB DEFAULT '[]'::jsonb,
    sources JSONB DEFAULT '[]'::jsonb,
    preferences_snapshot JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_destinations_region ON destinations(region_scope);
CREATE INDEX IF NOT EXISTS idx_trips_user ON trips(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_session ON chat_history(session_id);
