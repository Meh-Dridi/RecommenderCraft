from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from .recommender import find_best_recipe

views = Blueprint('views', __name__)

#defining the views for the website
@views.route('/')
@login_required
def home():
    return render_template("home.html", user=current_user)


@views.route('/recommend', methods=['GET', 'POST'])
def recommend():
    recommendations = []
    if request.method == 'POST':
        query = request.form.get("query")
        if query:
            recommendations = find_best_recipe(query)

    return render_template("recommend.html", recommendations=recommendations)