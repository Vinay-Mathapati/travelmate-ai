from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Destination
from app.schemas import DestinationDetailOut, DestinationSummaryOut
from app.services.weather_service import fetch_open_meteo_weather

router = APIRouter(prefix="/api/destinations", tags=["Destinations"])


@router.get("", response_model=List[DestinationSummaryOut])
def list_destinations(
    q: Optional[str] = Query(default=None, description="Search by name, location, or description"),
    category: Optional[str] = Query(default=None, description="Filter by tag/category"),
    region_scope: Optional[str] = Query(default=None, description="karnataka | india | international | all"),
    max_budget: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Destination)
    if region_scope and region_scope.lower() != "all":
        query = query.filter(Destination.region_scope == region_scope.lower())

    items = query.order_by(Destination.id.asc()).all()

    if q:
        q_lower = q.strip().lower()
        items = [
            d
            for d in items
            if q_lower in d.name.lower()
            or q_lower in d.location_label.lower()
            or q_lower in d.short_description.lower()
            or any(q_lower in t.lower() for t in (d.tags or []))
        ]

    if category and category.lower() != "all":
        cat_lower = category.strip().lower()
        items = [
            d
            for d in items
            if cat_lower == d.category.lower() or any(cat_lower == t.lower() for t in (d.tags or []))
        ]

    if max_budget is not None:
        items = [d for d in items if d.estimated_budget_inr <= max_budget]

    return items


@router.get("/{identifier}", response_model=DestinationDetailOut)
def get_destination(identifier: str, db: Session = Depends(get_db)):
    dest = None
    if identifier.isdigit():
        dest = db.query(Destination).filter(Destination.id == int(identifier)).first()
    if not dest:
        dest = db.query(Destination).filter(Destination.slug == identifier.lower()).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found.")
    return dest


@router.get("/{identifier}/weather")
async def get_destination_weather(identifier: str, db: Session = Depends(get_db)):
    dest = None
    if identifier.isdigit():
        dest = db.query(Destination).filter(Destination.id == int(identifier)).first()
    if not dest:
        dest = db.query(Destination).filter(Destination.slug == identifier.lower()).first()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found.")
    return await fetch_open_meteo_weather(dest.latitude, dest.longitude, dest.name)
