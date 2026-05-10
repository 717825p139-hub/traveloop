from flask import Blueprint, render_template, request, jsonify, abort
from flask_login import login_required, current_user
from datetime import datetime, timezone
from bson import ObjectId
from db import db as mongo_db

notes_bp = Blueprint("notes", __name__)


def _oid(s):
    try:
        return ObjectId(s)
    except Exception:
        abort(400)


@notes_bp.route("/trips/<trip_id>/notes")
@login_required
def trip_notes(trip_id):
    trip = mongo_db.trips.find_one({"_id": _oid(trip_id), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(404)
    notes = list(mongo_db.notes.find({"trip_id": _oid(trip_id)}, sort=[("updated_at", -1)]))
    return render_template("notes.html", trip=trip, notes=notes)


@notes_bp.route("/api/notes", methods=["POST"])
@login_required
def add_note():
    data = request.get_json()
    trip = mongo_db.trips.find_one({"_id": _oid(data.get("trip_id")), "user_id": ObjectId(current_user.id)})
    if not trip:
        abort(403)
    note_id = mongo_db.notes.insert_one({
        "trip_id": trip["_id"],
        "content": data.get("content", "").strip(),
        "note_date": data.get("note_date", ""),
        "updated_at": datetime.now(timezone.utc),
    }).inserted_id
    return jsonify({"_id": str(note_id)}), 201


@notes_bp.route("/api/notes/<note_id>", methods=["PUT"])
@login_required
def update_note(note_id):
    data = request.get_json()
    note = mongo_db.notes.find_one({"_id": _oid(note_id)})
    if not note:
        abort(404)
    mongo_db.trips.find_one({"_id": note["trip_id"], "user_id": ObjectId(current_user.id)}) or abort(403)
    mongo_db.notes.update_one({"_id": _oid(note_id)}, {"$set": {
        "content": data.get("content", note["content"]),
        "updated_at": datetime.now(timezone.utc),
    }})
    return jsonify({"ok": True})


@notes_bp.route("/api/notes/<note_id>", methods=["DELETE"])
@login_required
def delete_note(note_id):
    note = mongo_db.notes.find_one({"_id": _oid(note_id)})
    if not note:
        abort(404)
    mongo_db.trips.find_one({"_id": note["trip_id"], "user_id": ObjectId(current_user.id)}) or abort(403)
    mongo_db.notes.delete_one({"_id": _oid(note_id)})
    return jsonify({"ok": True})
