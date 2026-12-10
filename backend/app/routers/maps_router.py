from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Attraction, Destination, Hotel, Restaurant
from app.schemas import RouteWaypointsRequest
from app.services.maps_service import KNOWN_CITY_COORDS, compute_route

router = APIRouter(prefix="/api/maps", tags=["Maps & Routing"])


@router.get("/places")
def get_map_places(
    destination_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    dest_q = db.query(Destination)
    if destination_id:
        dest_q = dest_q.filter(Destination.id == destination_id)
    destinations = dest_q.all()

    attractions_q = db.query(Attraction)
    hotels_q = db.query(Hotel)
    restaurants_q = db.query(Restaurant)
    if destination_id:
        attractions_q = attractions_q.filter(Attraction.destination_id == destination_id)
        hotels_q = hotels_q.filter(Hotel.destination_id == destination_id)
        restaurants_q = restaurants_q.filter(Restaurant.destination_id == destination_id)

    return {
        "google_maps_configured": bool(settings.google_maps_api_key),
        "destinations": [
            {
                "id": d.id,
                "slug": d.slug,
                "name": d.name,
                "location_label": d.location_label,
                "category": d.category,
                "lat": d.latitude,
                "lng": d.longitude,
                "image_url": d.image_url,
                "estimated_budget_inr": d.estimated_budget_inr,
            }
            for d in destinations
        ],
        "attractions": [
            {
                "id": a.id,
                "destination_id": a.destination_id,
                "name": a.name,
                "category": a.category,
                "lat": a.latitude,
                "lng": a.longitude,
                "timings": a.timings,
                "entry_fee_inr": a.entry_fee_inr,
            }
            for a in attractions_q.all()
        ],
        "hotels": [
            {
                "id": h.id,
                "destination_id": h.destination_id,
                "name": h.name,
                "tier": h.tier,
                "approx_price_per_night_inr": h.approx_price_per_night_inr,
                "lat": h.latitude,
                "lng": h.longitude,
                "note": h.note,
            }
            for h in hotels_q.all()
        ],
        "restaurants": [
            {
                "id": r.id,
                "destination_id": r.destination_id,
                "name": r.name,
                "cuisine": r.cuisine,
                "specialty_dish": r.specialty_dish,
                "avg_cost_for_two_inr": r.avg_cost_for_two_inr,
                "lat": r.latitude,
                "lng": r.longitude,
            }
            for r in restaurants_q.all()
        ],
        "origin_hubs": [
            {"name": "Bengaluru", "lat": KNOWN_CITY_COORDS["bengaluru"][0], "lng": KNOWN_CITY_COORDS["bengaluru"][1]},
            {"name": "Mysuru", "lat": KNOWN_CITY_COORDS["mysuru"][0], "lng": KNOWN_CITY_COORDS["mysuru"][1]},
            {"name": "Mangaluru", "lat": KNOWN_CITY_COORDS["mangaluru"][0], "lng": KNOWN_CITY_COORDS["mangaluru"][1]},
            {"name": "Hubballi", "lat": KNOWN_CITY_COORDS["hubballi"][0], "lng": KNOWN_CITY_COORDS["hubballi"][1]},
        ],
    }


@router.post("/route")
async def calculate_multi_destination_route(payload: RouteWaypointsRequest):
    return await compute_route(payload.waypoints)
