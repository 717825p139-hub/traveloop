from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from datetime import datetime, timezone
from bson import ObjectId
import secrets
from db import db as mongo_db

trips_bp = Blueprint("trips", __name__)


def _oid(s):
    try:
        return ObjectId(s)
    except Exception:
        abort(404)


@trips_bp.route("/dashboard")
@login_required
def dashboard():
    trips = list(mongo_db.trips.find(
        {"user_id": ObjectId(current_user.id)},
        sort=[("created_at", -1)],
        limit=5
    ))
    return render_template("dashboard.html", trips=trips)


@trips_bp.route("/trips")
@login_required
def my_trips():
    trips = list(mongo_db.trips.find(
        {"user_id": ObjectId(current_user.id)},
        sort=[("start_date", 1)]
    ))
    return render_template("trips.html", trips=trips)


@trips_bp.route("/trips/new", methods=["GET", "POST"])
@login_required
def new_trip():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        start = request.form.get("start_date")
        end = request.form.get("end_date")
        description = request.form.get("description", "").strip()
        try:
            budget = float(request.form.get("budget") or 0)
        except ValueError:
            budget = 0.0
        is_public = bool(request.form.get("is_public"))
        if not name:
            flash("Trip name is required.", "danger")
        else:
            trip_id = mongo_db.trips.insert_one({
                "user_id": ObjectId(current_user.id),
                "name": name,
                "description": description,
                "cover_photo": "",
                "start_date": start,
                "end_date": end,
                "budget": budget,
                "is_public": is_public,
                "share_token": secrets.token_urlsafe(8),
                "created_at": datetime.now(timezone.utc),
            }).inserted_id
            flash("Trip created!", "success")
            return redirect(url_for("trips.trip_detail", trip_id=str(trip_id)))
    return render_template("trip_detail.html", trip=None, mode="create")


@trips_bp.route("/trips/<trip_id>")
@login_required
def trip_detail(trip_id):
    trip = mongo_db.trips.find_one({"_id": _oid(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(404)
    stops = list(mongo_db.stops.find({"trip_id": _oid(trip_id)}, sort=[("order", 1)]))
    for stop in stops:
        stop["activities"] = list(mongo_db.activities.find({"stop_id": stop["_id"]}, sort=[("time", 1)]))
    return render_template("trip_detail.html", trip=trip, stops=stops, mode="view")


@trips_bp.route("/trips/<trip_id>/edit", methods=["GET", "POST"])
@login_required
def edit_trip(trip_id):
    trip = mongo_db.trips.find_one({"_id": _oid(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(404)
    if request.method == "POST":
        mongo_db.trips.update_one({"_id": _oid(trip_id)}, {"$set": {
            "name": request.form.get("name", "").strip(),
            "description": request.form.get("description", "").strip(),
            "start_date": request.form.get("start_date"),
            "end_date": request.form.get("end_date"),
            "budget": float(request.form.get("budget") or 0) if request.form.get("budget", "").replace(".", "").isdigit() else 0,
            "is_public": bool(request.form.get("is_public")),
        }})
        flash("Trip updated.", "success")
        return redirect(url_for("trips.trip_detail", trip_id=trip_id))
    return render_template("trip_detail.html", trip=trip, mode="edit")


@trips_bp.route("/trips/<trip_id>/delete", methods=["POST"])
@login_required
def delete_trip(trip_id):
    oid = _oid(trip_id)
    mongo_db.trips.delete_one({"_id": oid, "user_id": ObjectId(current_user.id)})
    mongo_db.stops.delete_many({"trip_id": oid})
    mongo_db.activities.delete_many({"trip_id": oid})
    mongo_db.packing_items.delete_many({"trip_id": oid})
    mongo_db.notes.delete_many({"trip_id": oid})
    flash("Trip deleted.", "success")
    return redirect(url_for("trips.my_trips"))


@trips_bp.route("/trips/<trip_id>/itinerary")
@login_required
def trip_itinerary(trip_id):
    trip = mongo_db.trips.find_one({"_id": _oid(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(404)
    stops = list(mongo_db.stops.find({"trip_id": _oid(trip_id)}, sort=[("order", 1)]))
    for stop in stops:
        stop["activities"] = list(mongo_db.activities.find({"stop_id": stop["_id"]}, sort=[("time", 1)]))
    return render_template("itinerary.html", trip=trip, stops=stops)


@trips_bp.route("/share/<share_token>")
def public_trip(share_token):
    trip = mongo_db.trips.find_one({"share_token": share_token, "is_public": True})
    if not trip:
        abort(404)
    stops = list(mongo_db.stops.find({"trip_id": trip["_id"]}, sort=[("order", 1)]))
    for stop in stops:
        stop["activities"] = list(mongo_db.activities.find({"stop_id": stop["_id"]}, sort=[("time", 1)]))
    return render_template("public_trip.html", trip=trip, stops=stops)
