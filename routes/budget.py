from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from bson import ObjectId
from db import db as mongo_db

budget_bp = Blueprint("budget", __name__)


@budget_bp.route("/trips/<trip_id>/budget")
@login_required
def trip_budget(trip_id):
    try:
        oid = ObjectId(trip_id)
    except Exception:
        abort(404)
    trip = mongo_db.trips.find_one({"_id": oid, "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(404)

    activities = list(mongo_db.activities.find({"trip_id": oid}))
    categories = {}
    total = 0.0
    for act in activities:
        cat = act.get("category") or "Other"
        cost = float(act.get("cost") or 0)
        categories[cat] = categories.get(cat, 0) + cost
        total += cost

    budget = float(trip.get("budget") or 0)
    remaining = max(0, budget - total)

    return render_template("budget.html", trip=trip, categories=categories,
                           total=total, budget=budget, remaining=remaining)
