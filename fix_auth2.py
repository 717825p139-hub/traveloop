content = """from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime, timezone
from pymongo import MongoClient
from models.user import User
import os
from dotenv import load_dotenv
load_dotenv()

auth_bp = Blueprint("auth", __name__)
_client = MongoClient(os.getenv("MONGO_URI"))
_db = _client["traveloop"]

@auth_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("trips.dashboard"))
    return redirect(url_for("auth.login"))

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    from app import bcrypt
    if current_user.is_authenticated:
        return redirect(url_for("trips.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        doc = _db.users.find_one({"email": email})
        if doc and bcrypt.check_password_hash(doc["password_hash"], password):
            login_user(User(doc))
            return redirect(url_for("trips.dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    from app import bcrypt
    if current_user.is_authenticated:
        return redirect(url_for("trips.dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if _db.users.find_one({"email": email}):
            flash("Email already registered.", "danger")
        else:
            pw_hash = bcrypt.generate_password_hash(password).decode("utf-8")
            _db.users.insert_one({
                "name": name, "email": email, "password_hash": pw_hash,
                "avatar_url": "", "language": "en", "public_profile": False,
                "created_at": datetime.now(timezone.utc),
            })
            flash("Account created! Please log in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("signup.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
"""
with open("routes/auth.py", "w") as f:
    f.write(content)
print("Done!")