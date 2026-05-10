from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from bson import ObjectId
from db import db as mongo_db
from app import bcrypt

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        action = request.form.get("action")

        if action == "update_profile":
            name = request.form.get("name", "").strip()
            language = request.form.get("language", "en")
            public_profile = bool(request.form.get("public_profile"))
            if not name:
                flash("Name cannot be empty.", "danger")
            else:
                mongo_db.users.update_one(
                    {"_id": ObjectId(current_user.id)},
                    {"$set": {"name": name, "language": language, "public_profile": public_profile}},
                )
                flash("Profile updated.", "success")
            return redirect(url_for("profile.profile"))

        if action == "change_password":
            current_pw = request.form.get("current_password", "")
            new_pw = request.form.get("new_password", "")
            doc = mongo_db.users.find_one({"_id": ObjectId(current_user.id)})
            if not bcrypt.check_password_hash(doc["password_hash"], current_pw):
                flash("Current password is incorrect.", "danger")
            elif len(new_pw) < 8:
                flash("New password must be at least 8 characters.", "danger")
            else:
                pw_hash = bcrypt.generate_password_hash(new_pw).decode("utf-8")
                mongo_db.users.update_one(
                    {"_id": ObjectId(current_user.id)},
                    {"$set": {"password_hash": pw_hash}},
                )
                flash("Password changed successfully.", "success")
            return redirect(url_for("profile.profile"))

    trip_count = mongo_db.trips.count_documents({"user_id": ObjectId(current_user.id)})
    stop_count = mongo_db.stops.count_documents(
        {"trip_id": {"$in": [t["_id"] for t in mongo_db.trips.find({"user_id": ObjectId(current_user.id)}, {"_id": 1})]}}
    )
    return render_template("profile.html", trip_count=trip_count, stop_count=stop_count)
