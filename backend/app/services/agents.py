import logging
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, StateGraph
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Destination
from app.services.budget_service import calculate_trip_budget
from app.services.maps_service import compute_route, haversine_km, resolve_city_coords
from app.services.rag_service import rag_index
from app.services.weather_service import fetch_open_meteo_weather

logger = logging.getLogger(__name__)


class TravelGraphState(TypedDict, total=False):
    mode: str  # "plan" | "chat"
    query: str
    language: str
    starting_location: str
    destination_name: str
    num_days: int
    num_travellers: int
    total_budget_inr: int
    travel_type: str
    interests: List[str]
    preferences_memory: Dict[str, Any]
    chat_history_text: str

    # Populated by agents
    matched_destinations: List[Dict[str, Any]]
    primary_destination_id: Optional[int]
    rag_docs: List[Dict[str, Any]]
    weather_data: Dict[str, Any]
    route_data: Dict[str, Any]
    budget_data: Dict[str, Any]
    itinerary_days: List[Dict[str, Any]]
    response_text: str
    ai_mode: str
    agent_trace: List[Dict[str, Any]]


def _extract_preferences_from_message(msg: str, prev: Dict[str, Any]) -> Dict[str, Any]:
    """Extract and carry forward trip preferences mentioned in natural language."""
    prefs = dict(prev or {})
    lower = msg.lower()

    # Budget detection e.g., "under 8000", "₹10,000", "rs 15000"
    budget_match = re.search(r"(?:under|below|within|budget|₹|rs\.?)\s*([0-9][0-9,]{2,6})", lower)
    if budget_match:
        try:
            prefs["total_budget_inr"] = int(budget_match.group(1).replace(",", ""))
        except ValueError:
            pass

    # Duration detection e.g., "3-day", "4 days", "2 day"
    day_match = re.search(r"(\d+)\s*[-\s]?\s*days?", lower)
    if day_match:
        prefs["num_days"] = max(1, min(14, int(day_match.group(1))))

    # Travellers detection
    trav_match = re.search(r"(\d+)\s*(?:people|persons|travellers|travelers|friends|adults)", lower)
    if trav_match:
        prefs["num_travellers"] = max(1, min(20, int(trav_match.group(1))))

    for ttype in ["family", "friends", "solo", "couple"]:
        if ttype in lower:
            prefs["travel_type"] = ttype.capitalize()
            break

    return prefs


def _match_destination_from_db(db: Session, text: str) -> Optional[Destination]:
    lower = text.lower()
    all_dests = db.query(Destination).all()
    for d in all_dests:
        if d.name.lower() in lower or d.slug.lower() in lower:
            return d
    # Alias checks
    if "kodagu" in lower or "madikeri" in lower:
        return db.query(Destination).filter(Destination.slug == "coorg").first()
    if "mysore" in lower:
        return db.query(Destination).filter(Destination.slug == "mysuru").first()
    if "chikmagalur" in lower:
        return db.query(Destination).filter(Destination.slug == "chikkamagaluru").first()
    return None


def _get_gemini_llm():
    if not settings.gemini_api_key:
        return None
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            google_api_key=settings.gemini_api_key,
            temperature=0.35,
        )
    except Exception as exc:
        logger.warning("Failed to initialize Gemini LLM: %s", exc)
        return None


async def run_multi_agent_trip_plan(
    db: Session,
    starting_location: str,
    destination_query: str,
    departure_date: str,
    return_date: str,
    num_travellers: int,
    total_budget_inr: int,
    travel_type: str,
    interests: List[str],
) -> Dict[str, Any]:
    """Execute the 6-agent LangGraph pipeline to produce a verified, weather- and budget-aware itinerary."""
    try:
        d1 = datetime.strptime(departure_date, "%Y-%m-%d")
        d2 = datetime.strptime(return_date, "%Y-%m-%d")
        num_days = max(1, min(10, (d2 - d1).days + 1))
    except Exception:
        num_days = 3

    dest_obj = _match_destination_from_db(db, destination_query)
    if not dest_obj:
        # Pick best interest-aligned destination from DB if unknown query
        all_dests = db.query(Destination).all()
        dest_obj = all_dests[0] if all_dests else None

    async def destination_recommendation_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        if dest_obj:
            matched = [
                {
                    "id": dest_obj.id,
                    "name": dest_obj.name,
                    "location": dest_obj.location_label,
                    "tags": dest_obj.tags,
                    "lat": dest_obj.latitude,
                    "lng": dest_obj.longitude,
                }
            ]
            trace.append(
                {
                    "agent": "Destination Recommendation Agent",
                    "status": "completed",
                    "summary": f"Selected {dest_obj.name} ({dest_obj.location_label}) aligned with {', '.join(interests) or 'general tourism'}.",
                }
            )
            return {
                "matched_destinations": matched,
                "primary_destination_id": dest_obj.id,
                "destination_name": dest_obj.name,
                "agent_trace": trace,
            }
        trace.append(
            {
                "agent": "Destination Recommendation Agent",
                "status": "completed",
                "summary": f"Planning custom destination {destination_query}.",
            }
        )
        return {"matched_destinations": [], "agent_trace": trace}

    async def tourist_information_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        rag_query = f"{state.get('destination_name', destination_query)} {' '.join(interests)} attractions history"
        docs = rag_index.retrieve(rag_query, top_k=5)
        trace.append(
            {
                "agent": "Tourist Information Agent",
                "status": "completed",
                "summary": f"Retrieved {len(docs)} verified tourism knowledge passages from FAISS RAG index.",
            }
        )
        return {"rag_docs": docs, "agent_trace": trace}

    async def weather_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        if dest_obj:
            weather = await fetch_open_meteo_weather(dest_obj.latitude, dest_obj.longitude, dest_obj.name)
        else:
            coords = resolve_city_coords(destination_query)
            if coords:
                weather = await fetch_open_meteo_weather(coords[0], coords[1], destination_query)
            else:
                weather = {"status": "unavailable", "advisory": "Coordinates unavailable for weather lookup.", "daily": []}
        trace.append(
            {
                "agent": "Weather Agent",
                "status": weather.get("status", "completed"),
                "summary": weather.get("advisory", "Checked Open-Meteo forecast."),
            }
        )
        return {"weather_data": weather, "agent_trace": trace}

    async def route_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        origin_coords = resolve_city_coords(starting_location) or (12.9716, 77.5946)
        dest_coords = (
            (dest_obj.latitude, dest_obj.longitude)
            if dest_obj
            else (resolve_city_coords(destination_query) or (13.3161, 75.7720))
        )
        waypoints = [
            {"name": starting_location, "lat": origin_coords[0], "lng": origin_coords[1]},
            {"name": dest_obj.name if dest_obj else destination_query, "lat": dest_coords[0], "lng": dest_coords[1]},
        ]
        route = await compute_route(waypoints)
        trace.append(
            {
                "agent": "Route Agent",
                "status": "completed",
                "summary": f"{route['distance_km']} km (~{route['duration_minutes']} min) via {route['provider']}.",
            }
        )
        return {"route_data": route, "agent_trace": trace}

    async def budget_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        dist_km = state.get("route_data", {}).get("distance_km", 250.0)
        fees = sum(a.entry_fee_inr for a in (dest_obj.attractions if dest_obj else []))
        budget = calculate_trip_budget(
            total_budget_inr=total_budget_inr,
            num_days=num_days,
            num_travellers=num_travellers,
            distance_from_origin_km=dist_km,
            travel_type=travel_type,
            destination=dest_obj,
            attractions_fees_per_person=fees,
        )
        trace.append(
            {
                "agent": "Budget Agent",
                "status": "completed",
                "summary": f"Estimated ₹{budget['total_estimated_inr']:,} total (₹{budget['per_person_inr']:,}/person).",
            }
        )
        return {"budget_data": budget, "agent_trace": trace}

    async def travel_planning_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        budget = state.get("budget_data", {})
        weather = state.get("weather_data", {})
        route = state.get("route_data", {})
        daily_forecasts = weather.get("daily", [])
        attractions = list(dest_obj.attractions) if dest_obj else []
        restaurants = list(dest_obj.restaurants) if dest_obj else []

        # Prioritize attractions matching user interests
        interest_set = {i.lower() for i in interests}
        attractions.sort(
            key=lambda a: (
                0 if any(i in a.category.lower() or i in a.description.lower() for i in interest_set) else 1,
                a.id,
            )
        )

        # Distribute attractions across days cleanly
        days: List[Dict[str, Any]] = []
        per_day_budget = round(budget.get("total_estimated_inr", total_budget_inr) / max(1, num_days))
        outbound_km = route.get("distance_km", 240.0)
        outbound_min = route.get("duration_minutes", 300)

        for day_idx in range(1, num_days + 1):
            day_forecast = daily_forecasts[day_idx - 1] if (day_idx - 1) < len(daily_forecasts) else None
            weather_note = (
                f"{day_forecast['condition']} ({day_forecast['temp_min_c']}°C–{day_forecast['temp_max_c']}°C, "
                f"rain prob {day_forecast['precipitation_probability_max']}%)"
                if day_forecast
                else weather.get("advisory", "Check local forecast before departure.")
            )

            # Slice attractions for this day
            day_attrs = []
            if attractions:
                chunk_size = max(1, (len(attractions) + num_days - 1) // num_days)
                start = (day_idx - 1) * chunk_size
                day_attrs = attractions[start : start + chunk_size]
                if not day_attrs:
                    day_attrs = [attractions[(day_idx - 1) % len(attractions)]]

            places = [
                {
                    "name": a.name,
                    "duration_hours": a.visit_duration_hours,
                    "category": a.category,
                    "lat": a.latitude,
                    "lng": a.longitude,
                    "entry_fee_inr": a.entry_fee_inr,
                    "notes": a.tips or a.description,
                }
                for a in day_attrs
            ]

            # Calculate intra-day distance & travel time
            local_km = 0.0
            if len(day_attrs) >= 2:
                for idx in range(len(day_attrs) - 1):
                    local_km += (
                        haversine_km(
                            day_attrs[idx].latitude,
                            day_attrs[idx].longitude,
                            day_attrs[idx + 1].latitude,
                            day_attrs[idx + 1].longitude,
                        )
                        * 1.25
                    )
            elif day_attrs and dest_obj:
                local_km = haversine_km(dest_obj.latitude, dest_obj.longitude, day_attrs[0].latitude, day_attrs[0].longitude) * 2.0

            if day_idx == 1:
                day_dist = round(outbound_km + local_km, 1)
                day_time = outbound_min + max(25, round((local_km / 35.0) * 60))
                day_title = f"Arrival from {starting_location} & {places[0]['name'] if places else state['destination_name']}"
            elif day_idx == num_days and num_days > 1:
                day_dist = round(outbound_km + local_km, 1)
                day_time = outbound_min + max(20, round((local_km / 35.0) * 60))
                day_title = f"Morning Exploration & Return to {starting_location}"
            else:
                day_dist = round(max(12.0, local_km), 1)
                day_time = max(30, round((day_dist / 35.0) * 60))
                day_title = f"{state.get('destination_name', destination_query)} Highlights — {', '.join(p['name'] for p in places[:2])}"

            activities = []
            if day_idx == 1:
                activities.append(f"Depart {starting_location} early morning toward {state.get('destination_name', destination_query)}.")
            for p in places:
                activities.append(f"Visit {p['name']} ({p['duration_hours']} hrs) — {p['notes']}")
            if restaurants:
                rest = restaurants[(day_idx - 1) % len(restaurants)]
                activities.append(f"Try local cuisine at {rest.name} (Specialty: {rest.specialty_dish}, ~₹{rest.avg_cost_for_two_inr} for two).")
            if day_forecast and (day_forecast.get("precipitation_probability_max") or 0) >= 60:
                activities.append("Weather adjustment: Prioritize morning outdoor slots and keep evening indoor/cafe backup.")
            if day_idx == num_days and num_days > 1:
                activities.append(f"Begin return journey to {starting_location} by late afternoon.")

            total_visit_hrs = sum(p["duration_hours"] for p in places)
            days.append(
                {
                    "day_number": day_idx,
                    "title": day_title,
                    "places_to_visit": places,
                    "suggested_visit_duration": f"{total_visit_hrs:.1f} hrs sightseeing",
                    "estimated_distance_km": day_dist,
                    "travel_time_minutes": day_time,
                    "suggested_activities": activities,
                    "estimated_expenses_inr": per_day_budget,
                    "weather_note": weather_note,
                    "notes": f"Tailored for {travel_type} trip ({num_travellers} travellers).",
                }
            )

        ai_mode = "langgraph_rag_deterministic"
        llm = _get_gemini_llm()
        if llm:
            try:
                # Use Gemini to enrich day notes & travel tips strictly from verified facts
                prompt = (
                    f"You are TravelMate AI's Travel Planning Agent. Write a concise 2-sentence executive summary "
                    f"for a {num_days}-day {travel_type} trip from {starting_location} to {state.get('destination_name')} "
                    f"for {num_travellers} travellers within ₹{total_budget_inr}. "
                    f"Weather advisory: {weather.get('advisory')}. Do not invent hotel prices or live availability."
                )
                ai_resp = await llm.ainvoke(prompt)
                if days and getattr(ai_resp, "content", None):
                    days[0]["notes"] = str(ai_resp.content).strip()
                ai_mode = "langgraph_gemini_rag"
            except Exception as exc:
                logger.warning("Gemini summary enrichment failed, keeping grounded output: %s", exc)

        trace.append(
            {
                "agent": "Travel Planning Agent",
                "status": "completed",
                "summary": f"Assembled {len(days)}-day personalized itinerary ({ai_mode}).",
            }
        )
        return {"itinerary_days": days, "ai_mode": ai_mode, "agent_trace": trace}

    graph = StateGraph(TravelGraphState)
    graph.add_node("destination_recommendation", destination_recommendation_node)
    graph.add_node("tourist_information", tourist_information_node)
    graph.add_node("weather", weather_node)
    graph.add_node("route", route_node)
    graph.add_node("budget", budget_node)
    graph.add_node("travel_planning", travel_planning_node)

    graph.set_entry_point("destination_recommendation")
    graph.add_edge("destination_recommendation", "tourist_information")
    graph.add_edge("tourist_information", "weather")
    graph.add_edge("weather", "route")
    graph.add_edge("route", "budget")
    graph.add_edge("budget", "travel_planning")
    graph.add_edge("travel_planning", END)

    compiled = graph.compile()
    final_state = await compiled.ainvoke(
        {
            "mode": "plan",
            "starting_location": starting_location,
            "destination_name": dest_obj.name if dest_obj else destination_query,
            "num_days": num_days,
            "num_travellers": num_travellers,
            "total_budget_inr": total_budget_inr,
            "travel_type": travel_type,
            "interests": interests,
            "agent_trace": [],
        }
    )

    return {
        "destination_id": final_state.get("primary_destination_id"),
        "destination_name": final_state.get("destination_name", destination_query),
        "num_days": num_days,
        "weather_summary": final_state.get("weather_data", {}),
        "route_summary": final_state.get("route_data", {}),
        "budget": final_state.get("budget_data", {}),
        "itinerary_days": final_state.get("itinerary_days", []),
        "ai_mode": final_state.get("ai_mode", "langgraph_rag_deterministic"),
        "agent_trace": final_state.get("agent_trace", []),
    }


async def run_multi_agent_chat(
    db: Session,
    message: str,
    language: str,
    preferences_memory: Dict[str, Any],
    recent_history: List[Dict[str, str]],
) -> Dict[str, Any]:
    """Execute the LangGraph multi-agent RAG + live API pipeline for conversational travel assistance."""
    updated_prefs = _extract_preferences_from_message(message, preferences_memory)
    dest_obj = _match_destination_from_db(db, message)
    if not dest_obj and updated_prefs.get("destination"):
        dest_obj = _match_destination_from_db(db, updated_prefs["destination"])
    if dest_obj:
        updated_prefs["destination"] = dest_obj.name

    history_str = "\n".join(f"{h['role'].upper()}: {h['message']}" for h in recent_history[-6:])

    async def recommendation_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        all_dests = db.query(Destination).all()
        lower = message.lower()

        scored = []
        for d in all_dests:
            score = 0
            if dest_obj and d.id == dest_obj.id:
                score += 10
            if any(tag.lower() in lower for tag in d.tags):
                score += 3
            if "family" in lower and any(t in d.tags for t in ["Historical places", "Religious tourism", "Mountains"]):
                score += 2
            if "waterfall" in lower and "Waterfalls" in d.tags:
                score += 5
            if "budget" in lower and d.estimated_budget_inr <= 7500:
                score += 3
            scored.append((score, d))

        scored.sort(key=lambda x: x[0], reverse=True)
        top = [
            {
                "id": d.id,
                "name": d.name,
                "location": d.location_label,
                "budget_inr": d.estimated_budget_inr,
                "best_time": d.best_time_to_visit,
                "tags": d.tags,
            }
            for _, d in scored[:3]
        ]
        trace.append(
            {
                "agent": "Destination Recommendation Agent",
                "status": "completed",
                "summary": f"Matched destinations: {', '.join(t['name'] for t in top)}.",
            }
        )
        return {"matched_destinations": top, "agent_trace": trace}

    async def info_rag_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        rag_query = f"{message} {updated_prefs.get('destination', '')}"
        docs = rag_index.retrieve(rag_query, top_k=4)
        trace.append(
            {
                "agent": "Tourist Information Agent",
                "status": "completed",
                "summary": f"Retrieved {len(docs)} RAG documents from FAISS index.",
            }
        )
        return {"rag_docs": docs, "agent_trace": trace}

    async def weather_chat_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        target = dest_obj
        if not target and state.get("matched_destinations"):
            target = db.query(Destination).filter(Destination.id == state["matched_destinations"][0]["id"]).first()
        if target:
            w = await fetch_open_meteo_weather(target.latitude, target.longitude, target.name)
            trace.append(
                {
                    "agent": "Weather Agent",
                    "status": w.get("status", "unavailable"),
                    "summary": f"{target.name}: {w.get('advisory')}",
                }
            )
            return {"weather_data": w, "agent_trace": trace}
        return {"weather_data": {}, "agent_trace": trace}

    async def route_budget_chat_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        target = dest_obj
        if not target and state.get("matched_destinations"):
            target = db.query(Destination).filter(Destination.id == state["matched_destinations"][0]["id"]).first()
        if not target:
            return {"agent_trace": trace}

        origin = updated_prefs.get("starting_location", "Bengaluru")
        o_coords = resolve_city_coords(origin) or (12.9716, 77.5946)
        route = await compute_route(
            [
                {"name": origin, "lat": o_coords[0], "lng": o_coords[1]},
                {"name": target.name, "lat": target.latitude, "lng": target.longitude},
            ]
        )
        budget = calculate_trip_budget(
            total_budget_inr=updated_prefs.get("total_budget_inr", target.estimated_budget_inr),
            num_days=updated_prefs.get("num_days", target.ideal_days),
            num_travellers=updated_prefs.get("num_travellers", 2),
            distance_from_origin_km=route["distance_km"],
            travel_type=updated_prefs.get("travel_type", "Friends"),
            destination=target,
        )
        trace.append(
            {
                "agent": "Route Agent",
                "status": "completed",
                "summary": f"{origin} → {target.name}: {route['distance_km']} km (~{route['duration_minutes']} min).",
            }
        )
        trace.append(
            {
                "agent": "Budget Agent",
                "status": "completed",
                "summary": f"Budget estimate: ₹{budget['total_estimated_inr']:,} (₹{budget['per_person_inr']:,}/person).",
            }
        )
        return {"route_data": route, "budget_data": budget, "agent_trace": trace}

    async def synthesizer_node(state: TravelGraphState) -> TravelGraphState:
        trace = list(state.get("agent_trace", []))
        docs = state.get("rag_docs", [])
        weather = state.get("weather_data", {})
        route = state.get("route_data", {})
        budget = state.get("budget_data", {})
        matched = state.get("matched_destinations", [])

        lang_label = {"en": "English", "kn": "Kannada (ಕನ್ನಡ)", "hi": "Hindi (हिन्दी)"}.get(language, "English")

        llm = _get_gemini_llm()
        if llm:
            try:
                context_blocks = "\n".join(f"- [{d['destination']} / {d['topic']}]: {d['text']}" for d in docs)
                weather_str = (
                    f"Current weather at {weather.get('destination')}: {weather['current']['temperature_c']}°C, "
                    f"{weather['current']['condition']}. Advisory: {weather.get('advisory')}"
                    if weather.get("status") == "live" and weather.get("current")
                    else "Live weather unavailable."
                )
                route_str = (
                    f"Distance from {updated_prefs.get('starting_location', 'Bengaluru')}: {route.get('distance_km')} km "
                    f"(~{route.get('duration_minutes')} mins via {route.get('provider')})."
                    if route
                    else ""
                )
                budget_str = (
                    f"Reference budget calculation ({updated_prefs.get('num_days', 3)} days, "
                    f"{updated_prefs.get('num_travellers', 2)} travellers): Total ₹{budget.get('total_estimated_inr')}, "
                    f"Per-person ₹{budget.get('per_person_inr')} (Transport ₹{budget.get('transportation_inr')}, "
                    f"Stay ₹{budget.get('accommodation_inr')}, Food ₹{budget.get('food_inr')}, Sightseeing ₹{budget.get('sightseeing_inr')})."
                    if budget
                    else ""
                )
                sys_prompt = (
                    f"You are TravelMate AI, an intelligent Karnataka & India tourism guide. "
                    f"Respond strictly in {lang_label}. "
                    f"Use ONLY verified facts from the RAG knowledge, live weather, route, and budget data below. "
                    f"Never invent live hotel room availability, live ticket prices, or unverified weather.\n\n"
                    f"Remembered preferences: {updated_prefs}\n"
                    f"Recent conversation:\n{history_str}\n\n"
                    f"Verified RAG Context:\n{context_blocks}\n\n"
                    f"Weather: {weather_str}\nRoute: {route_str}\nBudget: {budget_str}"
                )
                ai_resp = await llm.ainvoke([("system", sys_prompt), ("human", message)])
                text = str(ai_resp.content).strip()
                trace.append({"agent": "Travel Planning Agent", "status": "completed", "summary": f"Generated {lang_label} response via Gemini + RAG."})
                return {"response_text": text, "ai_mode": "langgraph_gemini_rag", "agent_trace": trace}
            except Exception as exc:
                logger.warning("Gemini chat failed, using grounded RAG synthesis: %s", exc)

        # Grounded deterministic synthesis when GEMINI_API_KEY is not configured
        text = _build_grounded_fallback_reply(
            message=message,
            language=language,
            docs=docs,
            matched=matched,
            weather=weather,
            route=route,
            budget=budget,
            prefs=updated_prefs,
            dest_obj=dest_obj,
        )
        trace.append(
            {
                "agent": "Travel Planning Agent",
                "status": "completed",
                "summary": f"Synthesized grounded RAG + live API response in {lang_label} (Gemini key not configured).",
            }
        )
        return {"response_text": text, "ai_mode": "langgraph_rag_deterministic", "agent_trace": trace}

    graph = StateGraph(TravelGraphState)
    graph.add_node("recommendation", recommendation_node)
    graph.add_node("info_rag", info_rag_node)
    graph.add_node("weather_chat", weather_chat_node)
    graph.add_node("route_budget", route_budget_chat_node)
    graph.add_node("synthesizer", synthesizer_node)

    graph.set_entry_point("recommendation")
    graph.add_edge("recommendation", "info_rag")
    graph.add_edge("info_rag", "weather_chat")
    graph.add_edge("weather_chat", "route_budget")
    graph.add_edge("route_budget", "synthesizer")
    graph.add_edge("synthesizer", END)

    final_state = await graph.compile().ainvoke({"query": message, "language": language, "agent_trace": []})

    return {
        "reply": final_state.get("response_text", ""),
        "ai_mode": final_state.get("ai_mode", "langgraph_rag_deterministic"),
        "agent_trace": final_state.get("agent_trace", []),
        "sources": final_state.get("rag_docs", []),
        "preferences_snapshot": updated_prefs,
    }


def _build_grounded_fallback_reply(
    message: str,
    language: str,
    docs: List[Dict[str, Any]],
    matched: List[Dict[str, Any]],
    weather: Dict[str, Any],
    route: Dict[str, Any],
    budget: Dict[str, Any],
    prefs: Dict[str, Any],
    dest_obj: Optional[Destination],
) -> str:
    lower = message.lower()
    parts: List[str] = []

    if language == "kn":
        parts.append("ನಮಸ್ಕಾರ! TravelMate AI (ಪರಿಶೀಲಿಸಿದ ಪ್ರವಾಸೋದ್ಯಮ ಮಾಹಿತಿ + Open-Meteo ಹವಾಮಾನ):")
    elif language == "hi":
        parts.append("नमस्ते! TravelMate AI (सत्यापित पर्यटन जानकारी + Open-Meteo लाइव मौसम):")

    if "history" in lower and dest_obj:
        parts.append(f"**History of {dest_obj.name}:**\n{dest_obj.history}")
        if dest_obj.attractions:
            parts.append(
                "**Key Heritage Sites:** " + ", ".join(f"{a.name} ({a.timings})" for a in dest_obj.attractions[:4])
            )
    elif "waterfall" in lower:
        for d in docs:
            if "waterfall" in d["topic"].lower() or "waterfall" in d["text"].lower():
                parts.append(f"**{d['destination']} — {d['topic']}:**\n{d['text']}")
                break
        if matched:
            parts.append(
                "**Top Waterfall Destinations:** " + ", ".join(f"{m['name']} (Best: {m['best_time']})" for m in matched)
            )
    elif dest_obj:
        days = prefs.get("num_days", dest_obj.ideal_days)
        target_b = prefs.get("total_budget_inr", dest_obj.estimated_budget_inr)
        parts.append(f"**{dest_obj.name} ({dest_obj.location_label}) — {days}-Day Plan Guide (Target ₹{target_b:,})**")
        parts.append(dest_obj.overview)
        if dest_obj.attractions:
            parts.append(
                "**Recommended Places:**\n"
                + "\n".join(
                    f"- **{a.name}** ({a.visit_duration_hours}h, entry ₹{a.entry_fee_inr}) — {a.description}"
                    for a in dest_obj.attractions[:4]
                )
            )
    elif docs:
        parts.append("**Verified Recommendations:**")
        for d in docs[:2]:
            parts.append(f"- **{d['destination']} ({d['topic']}):** {d['text']}")

    if route and route.get("distance_km"):
        parts.append(
            f"**Route ({route.get('provider')}):** {route['distance_km']} km (~{route['duration_minutes']} mins) "
            f"from {prefs.get('starting_location', 'Bengaluru')}."
        )

    if budget:
        parts.append(
            f"**Estimated Budget Breakdown:** Total ₹{budget['total_estimated_inr']:,} "
            f"(₹{budget['per_person_inr']:,}/person) — Transport ₹{budget['transportation_inr']:,}, "
            f"Stay ₹{budget['accommodation_inr']:,}, Food ₹{budget['food_inr']:,}, Sightseeing ₹{budget['sightseeing_inr']:,}. "
            f"_{budget['notes']}_"
        )

    if weather and weather.get("status") == "live" and weather.get("current"):
        c = weather["current"]
        parts.append(
            f"**Live Weather ({weather.get('destination')} via Open-Meteo):** "
            f"{c['temperature_c']}°C, {c['condition']}, Humidity {c['humidity_percent']}%. "
            f"{weather.get('advisory', '')}"
        )

    if language == "kn":
        parts.append("_(ಗಮನಿಸಿ: GEMINI_API_KEY ಸೇರಿಸಿದಾಗ ಪೂರ್ಣ ಜನರೇಟಿವ್ ಕನ್ನಡ ಸಂಭಾಷಣೆ ಸಕ್ರಿಯಗೊಳ್ಳುತ್ತದೆ.)_")
    elif language == "hi":
        parts.append("_(नोट: GEMINI_API_KEY जोड़ने पर पूर्ण जनरेटिव हिंदी संवाद सक्रिय हो जाएगा।)_")
    else:
        parts.append("_(Note: Grounded in FAISS RAG + Open-Meteo live data. Add `GEMINI_API_KEY` in `.env` for full generative LLM prose.)_")

    return "\n\n".join(parts)
