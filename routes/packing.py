from flask import Blueprint, render_template, request, jsonify, redirect, url_for, abort
from flask_login import login_required, current_user
from bson import ObjectId
from db import db as mongo_db

packing_bp = Blueprint("packing", __name__)


def _oid(s):
    try:
        return ObjectId(s)
    except Exception:
        abort(400)


@packing_bp.route("/trips/<trip_id>/packing")
@login_required
def packing_list(trip_id):
    trip = mongo_db.trips.find_one({"_id": _oid(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(404)
    items = list(mongo_db.packing_items.find({"trip_id": _oid(trip_id)}, sort=[("category", 1), ("name", 1)]))
    return render_template("packing.html", trip=trip, items=items)


@packing_bp.route("/api/packing", methods=["POST"])
@login_required
def add_item():
    data = request.get_json()
    trip = mongo_db.trips.find_one({"_id": _oid(data.get("trip_id")), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(403)
    item_id = mongo_db.packing_items.insert_one({
        "trip_id": trip["_id"],
        "user_id": ObjectId(current_user.id),
        "name": data.get("name", "").strip(),
        "category": data.get("category", "General"),
        "is_packed": False,
    }).inserted_id
    return jsonify({"_id": str(item_id)}), 201


@packing_bp.route("/api/packing/<item_id>/toggle", methods=["POST"])
@login_required
def toggle_item(item_id):
    item = mongo_db.packing_items.find_one({"_id": _oid(item_id), "user_id": ObjectId(current_user.id)})
    if not item:
        abort(404)
    mongo_db.packing_items.update_one({"_id": _oid(item_id)}, {"$set": {"is_packed": not item.get("is_packed", False)}})
    return jsonify({"ok": True})


@packing_bp.route("/api/packing/<item_id>", methods=["DELETE"])
@login_required
def delete_item(item_id):
    mongo_db.packing_items.delete_one({"_id": _oid(item_id), "user_id": ObjectId(current_user.id)})
    return jsonify({"ok": True})
