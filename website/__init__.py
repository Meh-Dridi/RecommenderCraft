from flask import Flask
from flask_pymongo import PyMongo
from flask_login import LoginManager
from bson.objectid import ObjectId
from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data["_id"])  # Convert ObjectId to string
        self.name = user_data["firstName"]

DB_NAME = "first_db"  
mongo = PyMongo()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'this.is.a.secret.key'  # Replace with a strong secret key
    app.config['MONGO_URI'] = f'mongodb://localhost:27017/{DB_NAME}'  # MongoDB URI

    mongo.init_app(app)
    

    from .views import views
    from .auth import auth
    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')




    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        user_data = mongo.db.users.find_one({"_id": ObjectId(user_id)})  # Find user by ID
        if user_data:  
            return User(user_data)  # Convert dictionary to User object

        return None
    # Database connection test route
    @app.route('/test_db')
    def test_db():
        try:
            collections = mongo.db.list_collection_names()  # Fetch collection names
            return f"MongoDB connected! Collections: {collections}"
        except Exception as e:
            return f"Error connecting to MongoDB: {str(e)}"


    @app.route('/insert_test')
    def insert_test():
        test_data = {"name": "Mehdi", "learning": "Flask + MongoDB"}
        mongo.db.test_collection.insert_one(test_data)  # Creates 'test_collection'
        return "Test document inserted!"
    
    # Endpoint to retrieve and display all documents from the 'test_collection' in the database
    @app.route('/show_data')
    def show_data():
        data = list(mongo.db.test_collection.find())  # Retrieve all documents
        return {"documents": data}  # Return as JSON
    

    return app