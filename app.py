from flask import Flask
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
