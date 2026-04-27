"""Backend API tests for AI Travel Planner"""
import os
import requests
import pytest

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://trip-compass-ai-1.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"


# ─── Healthcheck ─────────────────────────────────────────────────────────────
def test_healthcheck():
    r = requests.get(f"{API}/")
    assert r.status_code == 200
    data = r.json()
    assert data.get("ok") is True
    assert data.get("app") == "ai-travel-planner"


# ─── Destinations ────────────────────────────────────────────────────────────
def test_destinations_default_returns_popular():
    r = requests.get(f"{API}/destinations/suggest")
    assert r.status_code == 200
    dests = r.json().get("destinations", [])
    assert isinstance(dests, list)
    assert len(dests) > 0
    assert "name" in dests[0] and "tag" in dests[0]


def test_destinations_query_match_japan():
    r = requests.get(f"{API}/destinations/suggest", params={"q": "jap"})
    assert r.status_code == 200
    names = [d["name"] for d in r.json().get("destinations", [])]
    assert any("Tokyo" in n or "Kyoto" in n for n in names)


# ─── Flights (mock fallback when no GROQ key) ────────────────────────────────
def test_flights_search_returns_5_with_required_fields():
    payload = {"origin": "New York", "destination": "Paris", "depart_date": "2026-05-10",
               "return_date": "2026-05-17", "travelers": 2}
    r = requests.post(f"{API}/flights/search", json=payload)
    assert r.status_code == 200
    flights = r.json().get("flights", [])
    assert len(flights) == 5
    required = {"airline", "depart_time", "arrive_time", "duration", "price_usd"}
    for f in flights:
        assert required.issubset(set(f.keys())), f"Missing keys in: {f}"
        assert isinstance(f["price_usd"], int)


# ─── Place image (Unsplash fallback) ─────────────────────────────────────────
def test_place_image_returns_url():
    r = requests.post(f"{API}/place-image", json={"query": "Eiffel Tower"})
    assert r.status_code == 200
    url = r.json().get("url", "")
    assert url.startswith("http")


# ─── /api/plan should 503 with empty GROQ key ───────────────────────────────
def test_plan_returns_503_when_no_groq_key():
    payload = {"destination": "Tokyo, Japan", "start_date": "2026-04-01",
               "end_date": "2026-04-04", "food_preferences": ["Vegetarian"], "travelers": 2}
    r = requests.post(f"{API}/plan", json=payload)
    assert r.status_code == 503
    detail = r.json().get("detail", "")
    assert "GROQ_API_KEY" in detail


# ─── Plans persistence (POST + GET, no _id leak) ─────────────────────────────
def test_save_plan_and_list_no_id_leak():
    plan_doc = {
        "destination": "TEST_City",
        "start_date": "2026-06-01",
        "end_date": "2026-06-03",
        "food_preferences": ["Vegan"],
        "plan": {"destination": "TEST_City", "summary": "test", "places": [], "itinerary": []},
    }
    r = requests.post(f"{API}/plans", json=plan_doc)
    assert r.status_code == 200
    saved = r.json()
    assert "id" in saved and saved["destination"] == "TEST_City"
    assert "_id" not in saved

    r2 = requests.get(f"{API}/plans")
    assert r2.status_code == 200
    plans = r2.json()
    assert isinstance(plans, list)
    for p in plans:
        assert "_id" not in p
    assert any(p["id"] == saved["id"] for p in plans)
