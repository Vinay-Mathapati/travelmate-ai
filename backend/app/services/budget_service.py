from typing import Any, Dict, List, Optional
from app.models import Destination


def calculate_trip_budget(
    total_budget_inr: int,
    num_days: int,
    num_travellers: int,
    distance_from_origin_km: float,
    travel_type: str,
    destination: Optional[Destination] = None,
    attractions_fees_per_person: int = 0,
    custom_allocations: Optional[Dict[str, int]] = None,
) -> Dict[str, Any]:
    """
    Compute accurate, deterministic INR budget breakdown across 5 categories:
    Transportation, Accommodation, Food, Sightseeing, Other expenses.
    """
    nights = max(1, num_days - 1) if num_days > 1 else 1
    rooms = max(1, (num_travellers + 1) // 2)

    if custom_allocations:
        transport = max(0, int(custom_allocations.get("transportation_inr", 0)))
        accom = max(0, int(custom_allocations.get("accommodation_inr", 0)))
        food = max(0, int(custom_allocations.get("food_inr", 0)))
        sightseeing = max(0, int(custom_allocations.get("sightseeing_inr", 0)))
        other = max(0, int(custom_allocations.get("other_inr", 0)))
    else:
        # Determine tier based on per-person-per-day budget
        per_person_per_day = total_budget_inr / max(1, num_travellers * num_days)
        is_budget_tight = per_person_per_day < 2600

        # 1. Transportation: round trip + local transit
        if is_budget_tight or travel_type == "Solo":
            # KSRTC bus / train + local scooter/shared auto
            intercity = round(max(450, distance_from_origin_km * 2 * 2.2) * num_travellers)
            local = round(350 * num_days * max(1, (num_travellers + 1) // 2))
        else:
            # Cab / AC train / car fuel
            intercity = round(max(1200, distance_from_origin_km * 2 * 12.0))
            if num_travellers > 4:
                intercity = round(intercity * 1.4)
            local = round(700 * num_days)
        transport = intercity + local

        # 2. Accommodation: reference property tariffs scaled to budget tier
        ref_nightly = 1500 if is_budget_tight else 3200
        if destination and destination.hotels:
            sorted_hotels = sorted(destination.hotels, key=lambda h: h.approx_price_per_night_inr)
            chosen_hotel = sorted_hotels[0] if is_budget_tight else sorted_hotels[-1]
            ref_nightly = chosen_hotel.approx_price_per_night_inr
        accom = round(ref_nightly * rooms * nights)

        # 3. Food
        food_per_person_day = 550 if is_budget_tight else 950
        food = round(food_per_person_day * num_travellers * num_days)

        # 4. Sightseeing
        base_entry = max(200, attractions_fees_per_person)
        sightseeing = round(base_entry * num_travellers)

        # 5. Other (buffer, local crafts, emergency)
        other = round(max(300, 0.08 * (transport + accom + food + sightseeing)))

        # Budget-aware optimization if estimated total exceeds target budget
        raw_total = transport + accom + food + sightseeing + other
        if raw_total > total_budget_inr:
            # Scale down discretionary/upgradeable levers transparently toward target budget
            scale = (total_budget_inr * 0.94) / max(1, raw_total)
            # Keep sightseeing fees intact, optimize stay & transport first
            accom = max(800 * nights, round(accom * scale))
            transport = max(500 * num_travellers, round(transport * scale))
            food = max(400 * num_travellers * num_days, round(food * max(scale, 0.72)))
            other = max(250, round(other * scale))

    total_estimated = transport + accom + food + sightseeing + other
    per_person = round(total_estimated / max(1, num_travellers))
    remaining = total_budget_inr - total_estimated

    if remaining < 0:
        notes = (
            f"Estimated cost exceeds your ₹{total_budget_inr:,} target by ₹{abs(remaining):,}. "
            "Consider KSRTC buses/trains, homestays, or trimming paid adventure activities."
        )
    elif remaining < total_budget_inr * 0.1:
        notes = "Tightly optimized to fit your budget with a modest contingency buffer."
    else:
        notes = f"Comfortably within budget with ₹{remaining:,} buffer remaining."

    return {
        "total_budget_inr": int(total_budget_inr),
        "transportation_inr": int(transport),
        "accommodation_inr": int(accom),
        "food_inr": int(food),
        "sightseeing_inr": int(sightseeing),
        "other_inr": int(other),
        "total_estimated_inr": int(total_estimated),
        "per_person_inr": int(per_person),
        "remaining_inr": int(remaining),
        "notes": notes,
    }
