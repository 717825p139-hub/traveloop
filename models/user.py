from flask_login import UserMixin


class User(UserMixin):
    """Wraps a MongoDB user document for Flask-Login."""

    def __init__(self, user_doc):
        self._doc = user_doc

    def get_id(self):
        return str(self._doc["_id"])

    @property
    def id(self):
        return str(self._doc["_id"])

    @property
    def name(self):
        return self._doc.get("name", "")

    @property
    def email(self):
        return self._doc.get("email", "")

    @property
    def avatar_url(self):
        return self._doc.get("avatar_url", "")

    @property
    def language(self):
        return self._doc.get("language", "en")

    @property
    def public_profile(self):
        return self._doc.get("public_profile", False)

    def to_dict(self):
        return {
            "_id": str(self._doc["_id"]),
            "name": self.name,
            "email": self.email,
            "avatar_url": self.avatar_url,
            "language": self.language,
            "public_profile": self.public_profile,
        }
