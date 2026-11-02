import joblib
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pandas as pd
from flask import request
from . import mongo
import logging
import os
# ---------------- Logging Setup ----------------
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Formatter
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# Console Handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

#File Handler
log_file_path = os.path.join("website", "recommender", "recommender.log")
file_handler = logging.FileHandler('app.log')
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Ajout Handlers 
if not logger.hasHandlers():
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

# ---------------- recharge de donnees, lazy loading pour SBERT embeddings et indice FAISS ----------------
model_SBERT = SentenceTransformer('all-MiniLM-L6-v2')

recipes_data = joblib.load("website/recommender/recipes_data.pkl")
_embeddings = None
_faiss_index = None

def load_embeddings():
    global _embeddings
    if _embeddings is None:
        logger.info("Loading SBERT embeddings...")
        _embeddings = np.load("website/recommender/embeddings.npy")
        faiss.normalize_L2(_embeddings)

        # Check for duplicate embeddings
        unique_embeddings = np.unique(_embeddings, axis=0)
        if len(_embeddings) != len(unique_embeddings):
            logger.warning(f"Duplicate embeddings detected: {len(_embeddings) - len(unique_embeddings)} duplicates found.")
            logger.warning("Consider cleaning your data and rebuilding the FAISS index.")
        else:
            logger.info("All SBERT embeddings are unique.")
    return _embeddings
def load_faiss_index():
    global _faiss_index
    if _faiss_index is None:
        logger.info("Loading FAISS index...")
        _faiss_index = faiss.read_index("website/recommender/faiss_index.index")
    return _faiss_index

# ---------------- MongoDB Initialization ----------------
try:
    if mongo.db.recipes.count_documents({}) == 0:
        logger.info("Recipes collection is empty. Loading data into MongoDB...")
        mongo.db.recipes.insert_many(recipes_data.to_dict(orient="records"))
        mongo.db.recipes.update_many({}, {"$rename": {"CLuster": "Cluster"}})
        logger.info("Cluster field renamed successfully.")
    else:
        logger.info("Recipes collection already exists. Skipping data insertion.")
        sample_doc = mongo.db.recipes.find_one({}, {"CLuster": 1})
        if sample_doc and "CLuster" in sample_doc:
            mongo.db.recipes.update_many({}, {"$rename": {"CLuster": "Cluster"}})
            logger.info("Fixed 'CLuster' field naming issue.")
except Exception as e:
    logger.error("Error initializing MongoDB connection or recipe collection:")
    logger.exception(e)

# ---------------- Recommendation Function ----------------
def find_best_recipe(query_text, top_n=10):
    if not query_text:
        logger.warning("Empty query provided.")
        return []

    try:
                # Encodage et normalization query
        query_embedding = model_SBERT.encode([query_text], convert_to_tensor=False)
        faiss.normalize_L2(query_embedding)

        # Query FAISS index with overfetch
        overfetch_k = top_n * 5
        index = load_faiss_index()
        distances, ids = index.search(np.array(query_embedding).astype('float32'), overfetch_k)

        # Flatten results
        ids = ids.flatten()
        distances = distances.flatten()

        #Get corresponding RecipeIds
        recipe_ids_raw = recipes_data.iloc[ids]["RecipeId"].tolist()
        recipe_ids_raw = [int(rid) for rid in recipe_ids_raw]
        logger.info(f"Retrieved recipe_ids from FAISS: {recipe_ids_raw}")

        if len(set(recipe_ids_raw)) == 1:
            logger.warning("All recommended recipes have the same RecipeId. Check for duplicate embeddings or bad index.")
        
        try:
            # Fetch full recipes from MongoDB
            recipes_cursor = mongo.db.recipes.find(
                {"RecipeId": {"$in": recipe_ids_raw}},
                {"Name": 1, "RecipeId": 1, "Description": 1, "AuthorName": 1, "Cluster": 1}
            )
            recipes_list = list(recipes_cursor)
        except Exception as db_err:
            logger.error("Failed to query MongoDB for recipes.")
            logger.exception(db_err)
            return [{"error": "MongoDB connection unavailable"}]

        logger.info(f"Recipes returned by MongoDB: {len(recipes_list)}")
        for recipe in recipes_list:
            logger.debug(recipe)

        if not recipes_list:
            logger.warning("No matching recipes found in MongoDB.")
            return []

        # Build recommendations
        best_fits = []
        seen_recipe_ids = set()

        for idx, dist in zip(ids, distances):
            if idx == -1 or idx >= len(recipes_data):
                continue

            recipe = recipes_data.iloc[idx]
            recipe_id = int(recipe["RecipeId"])

            if recipe_id in seen_recipe_ids:
                continue

            mongo_recipe = next((r for r in recipes_list if int(r.get("RecipeId")) == recipe_id), None)
            if not mongo_recipe:
                continue

            seen_recipe_ids.add(recipe_id)

            best_fits.append({
                'Recipe_Name': mongo_recipe.get("Name", "Unknown"),
                'RecipeId': recipe_id,
                'Description': mongo_recipe.get("Description", ""),
                'AuthorName': mongo_recipe.get("AuthorName", ""),
                'Cluster': mongo_recipe.get("Cluster", -1),
                'Similarity_Score': round(1 - 0.5 * dist, 4)
            })

            if len(best_fits) == top_n:
                break

        if not best_fits:
            logger.warning("No valid recommendations could be generated.")
            return []

        recommended = pd.DataFrame(best_fits).drop_duplicates(subset="RecipeId")
        recommended = recommended.sort_values(by="Similarity_Score", ascending=False)

        logger.info(f"Final top {len(recommended)} recommendations:")
        logger.info("\n" + recommended.to_string(index=False))

        return recommended.to_dict(orient="records")
    
    except Exception as e:
        logger.error("Unexpected error in recommendation pipeline.")
        logger.exception(e)
        return [{"error": "Internal recommendation error"}]

#---------------- Personalized Recommendations ----------------
from bson.objectid import ObjectId

def get_personalized_recommendations(user_id, top_n=6):
    try:
        user = mongo.db.users.find_one({"_id": ObjectId(user_id)})
        if not user or not user.get("saved_recipes"):
            return []
        
        saved_ids = user["saved_recipes"]
        
        # 1. Find the clusters of the user's saved recipes
        saved_recipes_cursor = mongo.db.recipes.find(
            {"RecipeId": {"$in": saved_ids}}, 
            {"Cluster": 1}
        )
        clusters = set(r.get("Cluster") for r in saved_recipes_cursor if r.get("Cluster") is not None)
        
        if not clusters:
            return []
            
        # 2. Find other recipes in those clusters that the user hasn't saved yet
        recommended_cursor = mongo.db.recipes.find(
            {
                "Cluster": {"$in": list(clusters)},
                "RecipeId": {"$nin": saved_ids}
            },
            {"Name": 1, "RecipeId": 1, "Description": 1, "AuthorName": 1, "Cluster": 1}
        ).limit(top_n)
        
        return list(recommended_cursor)
    except Exception as e:
        logger.error(f"Error generating personalized recommendations: {e}")
        return []