from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from . import mongo 
from flask_login import login_user, logout_user, login_required
from .models import User 
 

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = mongo.db.users.find_one({"email": email})  # Fetch user from MongoDB

        if user:
            if check_password_hash(user["password"], password):  # Verify hashed password
                user_obj = User(user)  # Pass the entire user document, not just `_id`
                login_user(user_obj, remember=True)  # Log in the user
                flash("Login successful!", category='success')
                return redirect(url_for("views.home"))
            else:
                flash("Incorrect password. Please try again.", category='error')
        else:
            flash("Email not found. Please sign up.", category='error')

    return render_template('login.html')  # Pass current user to template



@auth.route('/logout')
@login_required  # Ensure only logged-in users can log out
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
