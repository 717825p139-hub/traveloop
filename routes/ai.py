from flask import Blueprint, request, jsonify, abort
from flask_login import login_required, current_user
from bson import ObjectId
from db import db as mongo_db
import os

ai_bp = Blueprint("ai", __name__, url_prefix="/api/ai")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")


def _call_claude(system_prompt, user_prompt):
    """Call Claude API and return the text response."""
    import urllib.request
    import json

    payload = json.dumps({
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1024,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }).encode()

    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
    return data["content"][0]["text"]


@ai_bp.route("/suggest-activities", methods=["POST"])
@login_required
def suggest_activities():
    data = request.get_json()
    trip_id = data.get("trip_id")
    stop_id = data.get("stop_id")

    trip = mongo_db.trips.find_one({"_id": ObjectId(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(403)

    stop = mongo_db.stops.find_one({"_id": ObjectId(stop_id)})
    if not stop:
        abort(404)

    existing = list(mongo_db.activities.find({"stop_id": ObjectId(stop_id)}))
    existing_names = [a["name"] for a in existing]

    system = (
        "You are a knowledgeable travel planner. When asked for activity suggestions, "
        "respond ONLY with a valid JSON array of objects. Each object must have: "
        "name (string), category (one of: Sightseeing, Food, Transport, Adventure, Accommodation, Other), "
        "time (string HH:MM or empty), cost (number in USD), notes (short string). "
        "No markdown, no explanation, just the JSON array."
    )

    existing_str = ", ".join(existing_names) if existing_names else "none yet"
    user = (
        f"Suggest 5 great activities for a traveller visiting {stop['city']}"
        f"{', ' + stop.get('country','') if stop.get('country') else ''}. "
        f"Trip context: '{trip.get('description','') or trip['name']}'. "
        f"Already planned: {existing_str}. "
        f"Provide varied suggestions covering different parts of the day."
    )

    try:
        text = _call_claude(system, user)
        # strip possible markdown fences
        text = text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        import json
        suggestions = json.loads(text)
        return jsonify({"suggestions": suggestions})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ai_bp.route("/suggest-trip", methods=["POST"])
@login_required
def suggest_trip():
    data = request.get_json()
    preferences = data.get("preferences", "")
    budget = data.get("budget", "")
    duration = data.get("duration", "")
    style = data.get("style", "")

    system = (
        "You are an expert travel planner. When asked, respond ONLY with a valid JSON object. "
        "No markdown, no preamble. The object must have: "
        "name (trip name string), description (2-sentence string), "
        "stops (array of objects with: city, country, days (int), highlights (array of 3 strings))."
    )
    user = (
        f"Suggest a complete trip itinerary for someone who likes: {preferences}. "
        f"Budget: {budget or 'flexible'}. Duration: {duration or 'open'}. "
        f"Travel style: {style or 'mixed'}. "
        f"Include 3-5 stops with top highlights for each city."
    )

    try:
        text = _call_claude(system, user)
        text = text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        import json
        suggestion = json.loads(text)
        return jsonify({"suggestion": suggestion})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
