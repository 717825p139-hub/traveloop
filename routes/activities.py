from flask import Blueprint, request, jsonify, abort
from flask_login import login_required, current_user
from bson import ObjectId
from db import db as mongo_db

activities_bp = Blueprint("activities", __name__, url_prefix="/api/activities")


def _oid(s):
    try:
        return ObjectId(s)
    except Exception:
        abort(400)


def _owned_stop(stop_id):
    stop = mongo_db.stops.find_one({"_id": _oid(stop_id)})
    if not stop:
        abort(404)
    trip = mongo_db.trips.find_one({"_id": stop["trip_id"], "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(403)
    return stop


@activities_bp.route("", methods=["POST"])
@login_required
def add_activity():
    data = request.get_json()
    stop = _owned_stop(data.get("stop_id"))
    act_id = mongo_db.activities.insert_one({
        "stop_id": stop["_id"],
        "trip_id": stop["trip_id"],
        "name": data.get("name", "").strip(),
        "category": data.get("category", ""),
        "time": data.get("time", ""),
        "cost": float(data.get("cost") or 0),
        "notes": data.get("notes", ""),
    }).inserted_id
    return jsonify({"_id": str(act_id)}), 201


@activities_bp.route("/<act_id>", methods=["PUT"])
@login_required
def update_activity(act_id):
    data = request.get_json()
    act = mongo_db.activities.find_one({"_id": _oid(act_id)})
    if not act:
        abort(404)
    _owned_stop(str(act["stop_id"]))
    mongo_db.activities.update_one({"_id": _oid(act_id)}, {"$set": {
        "name": data.get("name", act["name"]),
        "category": data.get("category", act.get("category", "")),
        "time": data.get("time", act.get("time", "")),
        "cost": float(data.get("cost") or act.get("cost", 0)),
        "notes": data.get("notes", act.get("notes", "")),
    }})
    return jsonify({"ok": True})


@activities_bp.route("/<act_id>", methods=["DELETE"])
@login_required
def delete_activity(act_id):
    act = mongo_db.activities.find_one({"_id": _oid(act_id)})
    if not act:
        abort(404)
    _owned_stop(str(act["stop_id"]))
    mongo_db.activities.delete_one({"_id": _oid(act_id)})
    return jsonify({"ok": True})
