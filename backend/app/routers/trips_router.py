import secrets
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.database import get_db
from app.models import Destination, Itinerary, TravelBudget, Trip, User
from app.schemas import (
    BudgetOptimizeRequest,
    TripGenerateRequest,
    TripOut,
    TripSaveRequest,
    TripUpdateRequest,
)
from app.services.agents import _match_destination_from_db, run_multi_agent_trip_plan
from app.services.budget_service import calculate_trip_budget
from app.services.maps_service import haversine_km, resolve_city_coords

router = APIRouter(prefix="/api", tags=["Trips & Budget"])


@router.post("/trips/generate")
async def generate_trip_plan(payload: TripGenerateRequest, db: Session = Depends(get_db)):
    result = await run_multi_agent_trip_plan(
        db=db,
        starting_location=payload.starting_location,
        destination_query=payload.destination,
        departure_date=payload.departure_date,
        return_date=payload.return_date,
        num_travellers=payload.num_travellers,
        total_budget_inr=payload.total_budget_inr,
        travel_type=payload.travel_type,
        interests=payload.interests,
    )
    return result


@router.post("/budget/optimize")
async def optimize_budget(payload: BudgetOptimizeRequest, db: Session = Depends(get_db)):
    dest = _match_destination_from_db(db, payload.destination)
    origin_coords = resolve_city_coords(payload.starting_location) or (12.9716, 77.5946)
    dest_coords = (dest.latitude, dest.longitude) if dest else (13.3161, 75.7720)
    dist_km = round(haversine_km(origin_coords[0], origin_coords[1], dest_coords[0], dest_coords[1]) * 1.28, 1)
    fees = sum(a.entry_fee_inr for a in (dest.attractions if dest else []))

    budget = calculate_trip_budget(
        total_budget_inr=payload.total_budget_inr,
        num_days=payload.num_days,
        num_travellers=payload.num_travellers,
        distance_from_origin_km=dist_km,
        travel_type=payload.travel_type,
        destination=dest,
        attractions_fees_per_person=fees,
        custom_allocations=payload.custom_allocations,
    )
    return {
        "destination": dest.name if dest else payload.destination,
        "distance_km": dist_km,
        "budget": budget,
    }


@router.get("/trips", response_model=List[TripOut])
def list_my_trips(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(Trip)
        .filter(Trip.user_id == current_user.id)
        .order_by(Trip.updated_at.desc())
        .all()
    )


@router.post("/trips", response_model=TripOut, status_code=status.HTTP_201_CREATED)
def save_trip(
    payload: TripSaveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    dest_id = payload.destination_id
    if not dest_id:
        matched = db.query(Destination).filter(Destination.name.ilike(payload.destination_name)).first()
        if matched:
            dest_id = matched.id

    trip = Trip(
        user_id=current_user.id,
        title=payload.title.strip(),
        starting_location=payload.starting_location.strip(),
        destination_id=dest_id,
        destination_name=payload.destination_name.strip(),
        departure_date=payload.departure_date,
        return_date=payload.return_date,
        num_days=payload.num_days,
        num_travellers=payload.num_travellers,
        total_budget_inr=payload.total_budget_inr,
        travel_type=payload.travel_type,
        interests=payload.interests,
        weather_summary=payload.weather_summary,
        route_summary=payload.route_summary,
        ai_mode=payload.ai_mode,
        share_token=secrets.token_urlsafe(12),
    )
    db.add(trip)
    db.flush()

    for day in payload.itinerary_days:
        db.add(
            Itinerary(
                trip_id=trip.id,
                day_number=day.day_number,
                title=day.title,
                places_to_visit=day.places_to_visit,
                suggested_visit_duration=day.suggested_visit_duration,
                estimated_distance_km=day.estimated_distance_km,
                travel_time_minutes=day.travel_time_minutes,
                suggested_activities=day.suggested_activities,
                estimated_expenses_inr=day.estimated_expenses_inr,
                weather_note=day.weather_note,
                notes=day.notes,
            )
        )

    b = payload.budget
    db.add(
        TravelBudget(
            trip_id=trip.id,
            user_id=current_user.id,
            total_budget_inr=b.total_budget_inr,
            transportation_inr=b.transportation_inr,
            accommodation_inr=b.accommodation_inr,
            food_inr=b.food_inr,
            sightseeing_inr=b.sightseeing_inr,
            other_inr=b.other_inr,
            total_estimated_inr=b.total_estimated_inr,
            per_person_inr=b.per_person_inr,
            remaining_inr=b.remaining_inr,
            notes=b.notes,
        )
    )

    db.commit()
    db.refresh(trip)
    return trip


@router.get("/trips/share/{share_token}", response_model=TripOut)
def get_shared_trip(share_token: str, db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.share_token == share_token).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Shared itinerary not found.")
    return trip


@router.get("/trips/{trip_id}", response_model=TripOut)
def get_trip(trip_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")
    return trip


@router.put("/trips/{trip_id}", response_model=TripOut)
def update_trip(
    trip_id: int,
    payload: TripUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")

    if payload.title is not None:
        trip.title = payload.title.strip()
    if payload.total_budget_inr is not None:
        trip.total_budget_inr = payload.total_budget_inr
    if payload.num_travellers is not None:
        trip.num_travellers = payload.num_travellers
    if payload.travel_type is not None:
        trip.travel_type = payload.travel_type
    if payload.interests is not None:
        trip.interests = payload.interests

    if payload.itinerary_days is not None:
        db.query(Itinerary).filter(Itinerary.trip_id == trip.id).delete()
        for day in payload.itinerary_days:
            db.add(
                Itinerary(
                    trip_id=trip.id,
                    day_number=day.day_number,
                    title=day.title,
                    places_to_visit=day.places_to_visit,
                    suggested_visit_duration=day.suggested_visit_duration,
                    estimated_distance_km=day.estimated_distance_km,
                    travel_time_minutes=day.travel_time_minutes,
                    suggested_activities=day.suggested_activities,
                    estimated_expenses_inr=day.estimated_expenses_inr,
                    weather_note=day.weather_note,
                    notes=day.notes,
                )
            )

    if payload.budget is not None:
        b = payload.budget
        existing_budget = db.query(TravelBudget).filter(TravelBudget.trip_id == trip.id).first()
        if existing_budget:
            existing_budget.total_budget_inr = b.total_budget_inr
            existing_budget.transportation_inr = b.transportation_inr
            existing_budget.accommodation_inr = b.accommodation_inr
            existing_budget.food_inr = b.food_inr
            existing_budget.sightseeing_inr = b.sightseeing_inr
            existing_budget.other_inr = b.other_inr
            existing_budget.total_estimated_inr = b.total_estimated_inr
            existing_budget.per_person_inr = b.per_person_inr
            existing_budget.remaining_inr = b.remaining_inr
            existing_budget.notes = b.notes
    elif payload.total_budget_inr is not None:
        existing_budget = db.query(TravelBudget).filter(TravelBudget.trip_id == trip.id).first()
        if existing_budget:
            existing_budget.total_budget_inr = payload.total_budget_inr
            existing_budget.remaining_inr = payload.total_budget_inr - existing_budget.total_estimated_inr

    db.commit()
    db.refresh(trip)
    return trip


@router.delete("/trips/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    trip = db.query(Trip).filter(Trip.id == trip_id, Trip.user_id == current_user.id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found.")
    db.delete(trip)
    db.commit()
