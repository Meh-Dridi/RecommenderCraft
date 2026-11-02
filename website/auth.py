from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from . import mongo 
from flask_login import login_user, logout_user, login_required, current_user
from .models import User 
 

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = mongo.db.users.find_one({"email": email})  # recherche user dans MongoDB

        if user:
            if check_password_hash(user["password"], password):  # Verification hash du mot de passe 
                user_obj = User(user)  # trouver le document entier
                login_user(user_obj, remember=True)  # Login de l4utilisateur
                flash("Login successful!", category='success')
                return redirect(url_for("views.home"))
            else:
                flash("Incorrect password. Please try again.", category='error')
        else:
            flash("Email not found. Please sign up.", category='error')

    return render_template('login.html')  # Pass current user to template



@auth.route('/logout')
@login_required  
def logout():
    logout_user()  # Clears the user session
    flash("You have been logged out.", category='success')
    return redirect(url_for("auth.login"))  # Redirect to login page


@auth.route('/signUp', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        email = request.form.get('email')
        firstName= request.form.get('firstName')
        lastName = request.form.get('LastName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        existing_user = mongo.db.users.find_one({"email": email})
        if existing_user:
                    flash("An account with this email already exists. Please log in.", category='error')
                    return redirect(url_for('auth.login'))  # Redirect to login page if user exists         

        #basic validation checking
        elif len(email) < 4:
            flash("Email must be greater than 3 characters.", category='error')
        elif len(firstName) < 2:
            flash("First name must be greater than 1 character.", category='error')
        elif len(lastName) < 2:
            flash("Last name must be greater than 1 character.", category='error')
        elif password1 != password2:
            flash("Passwords don't match.", category="error")
        elif len(password1) < 7:
            flash("Password must be at least 7 characters long.", category="error")
        else:
            hashed_password = generate_password_hash(password1)  # Secure password storage

                        # Insert user into MongoDB
            mongo.db.users.insert_one({
                "email": email,
                "firstName": firstName,
                "lastName": lastName,
                "password": hashed_password
            })
            # Optionally, you can log the user in after sign-up
            flash(f"User {firstName} created successfully!", category='success')
            return render_template('login.html', text='plz login')
    return render_template('sign_up.html') 

from flask import jsonify
from bson.objectid import ObjectId
@auth.route('/save-recipe/<int:recipe_id>', methods=['POST'])
@login_required
def save_recipe(recipe_id):
    try:
        mongo.db.users.update_one(
            {"_id": ObjectId(current_user.id)},
            {"$addToSet": {"saved_recipes": recipe_id}}
        )
        return jsonify({"status": "success", "message": "Recipe saved!"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
from flask import jsonify

@auth.route('/get-saved-recipes', methods=['GET'])
@login_required
def get_saved_recipes():
    try:
        user = mongo.db.users.find_one({"_id": ObjectId(current_user.id)})
        saved_ids = user.get("saved_recipes", []) if user else []
        
        # Fetch matching recipe details from MongoDB
        recipes = list(mongo.db.recipes.find(
            {"RecipeId": {"$in": saved_ids}},
            {"Name": 1, "RecipeId": 1, "Description": 1, "AuthorName": 1, "_id": 0}
        ))
        return jsonify({"status": "success", "recipes": recipes}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@auth.route('/remove-recipe/<int:recipe_id>', methods=['POST'])
@login_required
def remove_recipe(recipe_id):
    try:
        mongo.db.users.update_one(
            {"_id": ObjectId(current_user.id)},
            {"$pull": {"saved_recipes": recipe_id}}
        )
        return jsonify({"status": "success", "message": "Recipe removed!"}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500