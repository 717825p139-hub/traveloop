# Install Brevo SDK
import subprocess
subprocess.run(["pip", "install", "sib-api-v3-sdk"], check=True)

# Create email utility
email_util = """import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
import os

def send_verification_email(to_email, to_name, verify_url):
    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key['api-key'] = os.getenv("BREVO_API_KEY")
    api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
        sib_api_v3_sdk.ApiClient(configuration)
    )
    sender = {
        "name": os.getenv("BREVO_SENDER_NAME", "Traveloop"),
        "email": os.getenv("BREVO_SENDER_EMAIL")
    }
    html_content = f\\"\\"\\"
    <!DOCTYPE html>
    <html>
    <body style='font-family:sans-serif;max-width:500px;margin:0 auto;padding:2rem'>
      <h2 style='color:#0F6E56'>🌿 Welcome to Traveloop!</h2>
      <p>Hi {to_name},</p>
      <p>Thanks for signing up! Please verify your email address to get started.</p>
      <a href='{verify_url}' style='display:inline-block;background:#1D9E75;color:#fff;padding:12px 24px;border-radius:8px;text-decoration:none;font-weight:500;margin:1rem 0'>Verify my email</a>
      <p style='color:#6b6b6b;font-size:13px'>If you didn't create this account, you can ignore this email.</p>
      <p style='color:#6b6b6b;font-size:13px'>Link not working? Copy this into your browser:<br>{verify_url}</p>
    </body>
    </html>
    \\"\\"\\"
    send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": to_email, "name": to_name}],
        sender=sender,
        subject="Verify your Traveloop account",
        html_content=html_content
    )
    try:
        api_instance.send_transac_email(send_smtp_email)
        return True
    except ApiException as e:
        print(f"Brevo error: {e}")
        return False
"""

with open("email_utils.py", "w") as f:
    f.write(email_util)
print("Created email_utils.py")

# Update auth.py with verification logic
auth_content = """from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from datetime import datetime, timezone
from models.user import User
import secrets
import os

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("trips.dashboard"))
    return redirect(url_for("auth.login"))

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    from app import bcrypt
    from db import db
    if current_user.is_authenticated:
        return redirect(url_for("trips.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        doc = db.users.find_one({"email": email})
        if doc and bcrypt.check_password_hash(doc["password_hash"], password):
            if not doc.get("is_verified", False):
                flash("Please verify your email before logging in. Check your inbox.", "danger")
                return render_template("login.html")
            login_user(User(doc))
            return redirect(url_for("trips.dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    from app import bcrypt
    from db import db
    from email_utils import send_verification_email
    from dotenv import load_dotenv
    load_dotenv()
    if current_user.is_authenticated:
        return redirect(url_for("trips.dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if db.users.find_one({"email": email}):
            flash("Email already registered.", "danger")
        else:
            pw_hash = bcrypt.generate_password_hash(password).decode("utf-8")
            token = secrets.token_urlsafe(32)
            db.users.insert_one({
                "name": name,
                "email": email,
                "password_hash": pw_hash,
                "avatar_url": "",
                "language": "en",
                "public_profile": False,
                "is_verified": False,
                "verify_token": token,
                "created_at": datetime.now(timezone.utc),
            })
            base_url = os.getenv("APP_BASE_URL", "http://127.0.0.1:5000")
            verify_url = f"{base_url}/verify/{token}"
            sent = send_verification_email(email, name, verify_url)
            if sent:
                flash("Account created! Please check your email to verify your account.", "success")
            else:
                flash("Account created but we could not send the verification email. Contact support.", "danger")
            return redirect(url_for("auth.login"))
    return render_template("signup.html")

@auth_bp.route("/verify/<token>")
def verify_email(token):
    from db import db
    user = db.users.find_one({"verify_token": token})
    if not user:
        flash("Invalid or expired verification link.", "danger")
        return redirect(url_for("auth.login"))
    db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"is_verified": True}, "$unset": {"verify_token": ""}}
    )
    flash("Email verified! You can now log in.", "success")
    return redirect(url_for("auth.login"))

@auth_bp.route("/resend-verification", methods=["GET", "POST"])
def resend_verification():
    from db import db
    from email_utils import send_verification_email
    from dotenv import load_dotenv
    load_dotenv()
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = db.users.find_one({"email": email, "is_verified": False})
        if user:
            token = secrets.token_urlsafe(32)
            db.users.update_one({"_id": user["_id"]}, {"$set": {"verify_token": token}})
            base_url = os.getenv("APP_BASE_URL", "http://127.0.0.1:5000")
            verify_url = f"{base_url}/verify/{token}"
            send_verification_email(email, user["name"], verify_url)
        flash("If that email exists and is unverified, we sent a new link.", "info")
        return redirect(url_for("auth.login"))
    return render_template("resend_verification.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
"""

with open("routes/auth.py", "w") as f:
    f.write(auth_content)
print("Updated routes/auth.py")

# Create resend verification template
resend_html = """{% extends "base.html" %}
{% block title %}Resend Verification – Traveloop{% endblock %}
{% block content %}
<div class="auth-wrap">
  <div class="auth-card">
    <div class="auth-logo">🌿 Traveloop</div>
    <h1 class="auth-title">Resend verification</h1>
    <p class="auth-sub">Enter your email and we'll send a new verification link.</p>
    <form method="POST">
      <div class="form-group">
        <label>Email</label>
        <input type="email" name="email" placeholder="you@email.com" required>
      </div>
      <button type="submit" class="btn-primary btn-block">Send link</button>
    </form>
    <p class="auth-footer"><a href="/login">Back to sign in</a></p>
  </div>
</div>
{% endblock %}
"""

with open("templates/resend_verification.html", "w") as f:
    f.write(resend_html)
print("Created resend_verification.html")

# Update login.html to add resend link
with open("templates/login.html", "r", encoding="utf-8") as f:
    login_html = f.read()

if "resend-verification" not in login_html:
    login_html = login_html.replace(
        '<p class="auth-footer">No account? <a href="{{ url_for(\'auth.signup\') }}">Create one</a></p>',
        '<p class="auth-footer">No account? <a href="{{ url_for(\'auth.signup\') }}">Create one</a></p>\n    <p class="auth-footer"><a href="{{ url_for(\'auth.resend_verification\') }}">Resend verification email</a></p>'
    )
    with open("templates/login.html", "w", encoding="utf-8") as f:
        f.write(login_html)
    print("Updated login.html")

print("\nAll done! Now add to your .env:")
print("BREVO_API_KEY=your-key")
print("BREVO_SENDER_EMAIL=your-verified-email@example.com")
print("BREVO_SENDER_NAME=Traveloop")
print("APP_BASE_URL=http://127.0.0.1:5000")