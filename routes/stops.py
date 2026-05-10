from flask import Blueprint, request, jsonify, abort
from flask_login import login_required, current_user
from datetime import datetime, timezone
from bson import ObjectId
from db import db as mongo_db

stops_bp = Blueprint("stops", __name__, url_prefix="/api/stops")


def _oid(s):
    try:
        return ObjectId(s)
    except Exception:
        abort(400)


def _owned_trip(trip_id):
    trip = mongo_db.trips.find_one({"_id": _oid(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(403)
    return trip


@stops_bp.route("", methods=["POST"])
@login_required
def add_stop():
    data = request.get_json()
    trip = _owned_trip(data.get("trip_id"))
    count = mongo_db.stops.count_documents({"trip_id": trip["_id"]})
    stop_id = mongo_db.stops.insert_one({
        "trip_id": trip["_id"],
        "city": data.get("city", "").strip(),
        "country": data.get("country", "").strip(),
        "order": count,
        "arrival_date": data.get("arrival_date", ""),
        "departure_date": data.get("departure_date", ""),
    }).inserted_id
    return jsonify({"_id": str(stop_id)}), 201


@stops_bp.route("/<stop_id>", methods=["PUT"])
@login_required
def update_stop(stop_id):
    data = request.get_json()
    stop = mongo_db.stops.find_one({"_id": _oid(stop_id)})
    if not stop:
        abort(404)
    _owned_trip(str(stop["trip_id"]))
    mongo_db.stops.update_one({"_id": _oid(stop_id)}, {"$set": {
        "city": data.get("city", stop["city"]),
        "country": data.get("country", stop.get("country", "")),
        "arrival_date": data.get("arrival_date", stop.get("arrival_date", "")),
        "departure_date": data.get("departure_date", stop.get("departure_date", "")),
    }})
    return jsonify({"ok": True})


@stops_bp.route("/<stop_id>", methods=["DELETE"])
@login_required
def delete_stop(stop_id):
    stop = mongo_db.stops.find_one({"_id": _oid(stop_id)})
    if not stop:
        abort(404)
    _owned_trip(str(stop["trip_id"]))
    mongo_db.stops.delete_one({"_id": _oid(stop_id)})
    mongo_db.activities.delete_many({"stop_id": _oid(stop_id)})
    return jsonify({"ok": True})
