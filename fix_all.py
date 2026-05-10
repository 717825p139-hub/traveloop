import os

# Write a shared db.py module that all routes will use
db_module = """from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
_client = MongoClient(os.getenv("MONGO_URI"))
db = _client["traveloop"]
"""

with open("db.py", "w") as f:
    f.write(db_module)

# Now fix every route file to use db.py instead of mongo
import glob

fixes = {
    "routes/trips.py": ("from app import mongo", "from db import db as mongo_db"),
    "routes/stops.py": ("from app import mongo", "from db import db as mongo_db"),
    "routes/activities.py": ("from app import mongo", "from db import db as mongo_db"),
    "routes/budget.py": ("from app import mongo", "from db import db as mongo_db"),
    "routes/packing.py": ("from app import mongo", "from db import db as mongo_db"),
    "routes/notes.py": ("from app import mongo", "from db import db as mongo_db"),
    "routes/profile.py": ("from app import mongo, bcrypt", "from db import db as mongo_db\nfrom app import bcrypt"),
    "routes/cities.py": ("from app import mongo", "from db import db as mongo_db"),
}

for filepath, (old, new) in fixes.items():
    try:
        with open(filepath, "r") as f:
            content = f.read()
        content = content.replace(old, new)
        content = content.replace("mongo.db.", "mongo_db.")
        with open(filepath, "w") as f:
            f.write(content)
        print(f"Fixed {filepath}")
    except Exception as e:
        print(f"Skipped {filepath}: {e}")

# Fix app.py to not use Flask-PyMongo at all
app_content = """from flask import Flask
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import Config

bcrypt = Bcrypt()
login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id):
    from models.user import User
    from bson import ObjectId
    from db import db
    doc = db.users.find_one({"_id": ObjectId(user_id)})
    return User(doc) if doc else None


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    from routes.auth import auth_bp
    from routes.trips import trips_bp
    from routes.stops import stops_bp
    from routes.activities import activities_bp
    from routes.budget import budget_bp
    from routes.packing import packing_bp
    from routes.notes import notes_bp
    from routes.cities import cities_bp
    from routes.profile import profile_bp
    from routes.ai import ai_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(trips_bp)
    app.register_blueprint(stops_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(packing_bp)
    app.register_blueprint(notes_bp)
    app.register_blueprint(cities_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(ai_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
"""

with open("app.py", "w") as f:
    f.write(app_content)
print("Fixed app.py")
print("All done!")