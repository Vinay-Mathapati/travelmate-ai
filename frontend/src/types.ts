export interface User {
  id: number;
  full_name: string;
  email: string;
  preferred_language: 'en' | 'kn' | 'hi';
  created_at: string;
}

export interface DestinationSummary {
  id: number;
  slug: string;
  name: string;
  state: string;
  country: string;
  region_scope: string;
  location_label: string;
  category: string;
  tags: string[];
  short_description: string;
  best_time_to_visit: string;
  estimated_budget_inr: number;
  ideal_days: number;
  latitude: number;
  longitude: number;
  image_url: string;
  rating: number;
}

export interface Attraction {
  id: number;
  name: string;
  category: string;
  description: string;
  visit_duration_hours: number;
  entry_fee_inr: number;
  best_time_of_day: string;
  latitude: number;
  longitude: number;
  timings: string;
  tips: string;
}

export interface Hotel {
  id: number;
  name: string;
  tier: string;
  approx_price_per_night_inr: number;
  rating: number;
  amenities: string[];
  address: string;
  latitude: number;
  longitude: number;
  note: string;
}

export interface Restaurant {
  id: number;
  name: string;
  cuisine: string;
  price_range: string;
  avg_cost_for_two_inr: number;
  specialty_dish: string;
  rating: number;
  address: string;
  latitude: number;
  longitude: number;
}

export interface DestinationDetail extends DestinationSummary {
  overview: string;
  history: string;
  gallery_urls: string[];
  attractions: Attraction[];
  hotels: Hotel[];
  restaurants: Restaurant[];
}

export interface WeatherForecastDay {
  date: string;
  condition: string;
  temp_max_c: number | null;
  temp_min_c: number | null;
  precipitation_probability_max: number;
}

export interface WeatherSummary {
  status: string;
  provider?: string;
  destination?: string;
  current?: {
    temperature_c: number;
    apparent_temperature_c: number;
    humidity_percent: number;
    wind_speed_kmh: number;
    condition: string;
  } | null;
  daily?: WeatherForecastDay[];
  advisory?: string;
}

export interface ItineraryPlace {
  name: string;
  duration_hours: number;
  category: string;
  lat?: number;
  lng?: number;
  entry_fee_inr?: number;
  notes?: string;
}

export interface ItineraryDay {
  id?: number;
  day_number: number;
  title: string;
  places_to_visit: ItineraryPlace[];
  suggested_visit_duration: string;
  estimated_distance_km: number;
  travel_time_minutes: number;
  suggested_activities: string[];
  estimated_expenses_inr: number;
  weather_note: string;
  notes: string;
}

export interface TravelBudget {
  total_budget_inr: number;
  transportation_inr: number;
  accommodation_inr: number;
  food_inr: number;
  sightseeing_inr: number;
  other_inr: number;
  total_estimated_inr: number;
  per_person_inr: number;
  remaining_inr: number;
  notes: string;
}

export interface AgentTraceItem {
  agent: string;
  status: string;
  summary: string;
}

export interface GeneratedTripPlan {
  destination_id: number | null;
  destination_name: string;
  num_days: number;
  weather_summary: WeatherSummary;
  route_summary: {
    provider: string;
    distance_km: number;
    duration_minutes: number;
    legs: { from: string; to: string; distance_km: number; duration_minutes: number }[];
    geometry: [number, number][];
    note: string;
  };
  budget: TravelBudget;
  itinerary_days: ItineraryDay[];
  ai_mode: string;
  agent_trace: AgentTraceItem[];
}

export interface SavedTrip {
  id: number;
  user_id: number;
  title: string;
  starting_location: string;
  destination_id: number | null;
  destination_name: string;
  departure_date: string;
  return_date: string;
  num_days: number;
  num_travellers: number;
  total_budget_inr: number;
  travel_type: string;
  interests: string[];
  weather_summary: WeatherSummary;
  route_summary: any;
  ai_mode: string;
  share_token: string;
  created_at: string;
  updated_at: string;
  itineraries: ItineraryDay[];
  budget: TravelBudget | null;
}

export interface ChatMessage {
  id?: number;
  session_id: string;
  role: 'user' | 'assistant';
  language: 'en' | 'kn' | 'hi';
  message: string;
  ai_mode?: string;
  agent_trace?: AgentTraceItem[];
  sources?: { destination: string; topic: string; text: string; score: number }[];
  preferences_snapshot?: Record<string, any>;
  created_at?: string;
}
