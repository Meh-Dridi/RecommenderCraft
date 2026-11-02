from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from .recommender import find_best_recipe, get_personalized_recommendations

views = Blueprint('views', __name__)

#definition des views pour le site
@views.route('/')
@login_required
def home():
    personalized_recipes = []
    if current_user.is_authenticated:
        personalized_recipes = get_personalized_recommendations(current_user.id)
    return render_template('home.html', personalized_recipes=personalized_recipes)


@views.route('/recommend', methods=['GET', 'POST'])
def recommend():
    recommendations = []
    query = ""
    if request.method == 'POST':
        query = request.form.get("query")
        if query:
            recommendations = find_best_recipe(query)

    return render_template("recommend.html", recommendations=recommendations, query=query)