from bson.objectid import ObjectId
from flask_login import UserMixin
from . import mongo

class User(UserMixin):
    """User model compatible with MongoDB."""
    def __init__(self, user_data):
        self.id = str(user_data["_id"])  # Convert MongoDB ObjectId to string
        self.email = user_data["email"]
        self.password = user_data["password"]
        self.firstName = user_data["firstName"]

    @staticmethod
    def get(user_id):
        """Retrieve user by ID."""
        user_data = mongo.db.users.find_one({"_id": ObjectId(user_id)})
        return User(user_data) if user_data else None

