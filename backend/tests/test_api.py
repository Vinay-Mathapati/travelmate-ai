from fastapi.testclient import TestClient
from app.main import app


def test_health_and_destinations():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "ok"
        assert data["rag_documents_indexed"] > 10

        dest_res = client.get("/api/destinations?region_scope=karnataka")
        assert dest_res.status_code == 200
        dests = dest_res.json()
        names = {d["name"] for d in dests}
        for expected in [
            "Chikkamagaluru",
            "Coorg",
            "Hampi",
            "Gokarna",
            "Mysuru",
            "Badami",
            "Jog Falls",
            "Dandeli",
            "Udupi",
            "Murudeshwar",
        ]:
            assert expected in names

        # Category filter check
        wf_res = client.get("/api/destinations?category=Waterfalls")
        assert wf_res.status_code == 200
        assert any(d["name"] == "Jog Falls" for d in wf_res.json())


def test_auth_trip_isolation_and_budget():
    with TestClient(app) as client:
        # Login demo user
        login_res = client.post(
            "/api/auth/login",
            json={"email": "demo@travelmate.ai", "password": "TravelMate@2026"},
        )
        assert login_res.status_code == 200
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Generate itinerary
        gen_res = client.post(
            "/api/trips/generate",
            json={
                "starting_location": "Bengaluru",
                "destination": "Chikkamagaluru",
                "departure_date": "2026-12-20",
                "return_date": "2026-12-22",
                "num_travellers": 2,
                "total_budget_inr": 8000,
                "travel_type": "Friends",
                "interests": ["Nature", "Adventure"],
            },
        )
        assert gen_res.status_code == 200
        plan = gen_res.json()
        assert plan["num_days"] == 3
        assert len(plan["itinerary_days"]) == 3
        assert len(plan["agent_trace"]) == 6

        # Save trip
        save_res = client.post(
            "/api/trips",
            headers=headers,
            json={
                "title": "Chikkamagaluru Coffee & Peaks",
                "starting_location": "Bengaluru",
                "destination_id": plan["destination_id"],
                "destination_name": plan["destination_name"],
                "departure_date": "2026-12-20",
                "return_date": "2026-12-22",
                "num_days": plan["num_days"],
                "num_travellers": 2,
                "total_budget_inr": 8000,
                "travel_type": "Friends",
                "interests": ["Nature", "Adventure"],
                "weather_summary": plan["weather_summary"],
                "route_summary": plan["route_summary"],
                "ai_mode": plan["ai_mode"],
                "itinerary_days": plan["itinerary_days"],
                "budget": plan["budget"],
            },
        )
        assert save_res.status_code == 201
        trip_id = save_res.json()["id"]
        share_token = save_res.json()["share_token"]

        # Share endpoint works publicly
        share_res = client.get(f"/api/trips/share/{share_token}")
        assert share_res.status_code == 200

        # Another user cannot read/delete demo user's trip
        reg2 = client.post(
            "/api/auth/register",
            json={
                "full_name": "Other User",
                "email": "other_test_user@travelmate.ai",
                "password": "Password123!",
                "preferred_language": "en",
            },
        )
        if reg2.status_code == 409:
            reg2 = client.post(
                "/api/auth/login",
                json={"email": "other_test_user@travelmate.ai", "password": "Password123!"},
            )
        token2 = reg2.json()["access_token"]
        res_forbidden = client.get(f"/api/trips/{trip_id}", headers={"Authorization": f"Bearer {token2}"})
        assert res_forbidden.status_code == 404

        # Delete trip as owner
        del_res = client.delete(f"/api/trips/{trip_id}", headers=headers)
        assert del_res.status_code == 204


def test_chatbot_and_memory():
    with TestClient(app) as client:
        sess = "pytest-session-001"
        client.delete(f"/api/chat/{sess}")

        r1 = client.post(
            "/api/chat",
            json={"message": "Plan a 3-day trip to Hampi under 8000", "session_id": sess, "language": "en"},
        )
        assert r1.status_code == 200
        d1 = r1.json()
        assert "Hampi" in d1["message"]
        assert d1["preferences_snapshot"].get("destination") == "Hampi"
        assert d1["preferences_snapshot"].get("num_days") == 3

        r2 = client.post(
            "/api/chat",
            json={"message": "Explain the history", "session_id": sess, "language": "en"},
        )
        assert r2.status_code == 200
        d2 = r2.json()
        assert "Vijayanagara" in d2["message"]

        # Multilingual chat (Kannada)
        r3 = client.post(
            "/api/chat",
            json={"message": "Suggest waterfalls near Bengaluru", "session_id": sess, "language": "kn"},
        )
        assert r3.status_code == 200
        assert r3.json()["language"] == "kn"


def test_maps_and_budget_optimize():
    with TestClient(app) as client:
        places = client.get("/api/maps/places")
        assert places.status_code == 200
        pdata = places.json()
        assert len(pdata["destinations"]) >= 10
        assert len(pdata["attractions"]) >= 20

        route = client.post(
            "/api/maps/route",
            json={
                "waypoints": [
                    {"name": "Bengaluru", "lat": 12.9716, "lng": 77.5946},
                    {"name": "Coorg", "lat": 12.4244, "lng": 75.7382},
                ]
            },
        )
        assert route.status_code == 200
        assert route.json()["distance_km"] > 150

        budget = client.post(
            "/api/budget/optimize",
            json={
                "destination": "Chikkamagaluru",
                "starting_location": "Bengaluru",
                "num_days": 3,
                "num_travellers": 2,
                "total_budget_inr": 8000,
                "travel_type": "Friends",
                "interests": ["Nature"],
            },
        )
        assert budget.status_code == 200
        b = budget.json()["budget"]
        assert b["total_estimated_inr"] == (
            b["transportation_inr"]
            + b["accommodation_inr"]
            + b["food_inr"]
            + b["sightseeing_inr"]
            + b["other_inr"]
        )
        assert b["remaining_inr"] == b["total_budget_inr"] - b["total_estimated_inr"]

