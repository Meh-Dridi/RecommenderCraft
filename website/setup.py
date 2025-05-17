'''from .singleton_resources import RecommenderResources
from . import mongo
import logging

logger = logging.getLogger(__name__)

def initialize_mongo_if_needed():
    try:
        recipes_data = RecommenderResources.get_recipes_data()
        if mongo.db.recipes.count_documents({}) == 0:
            logger.info("MongoDB empty. Loading recipes...")
            mongo.db.recipes.insert_many(recipes_data.to_dict(orient="records"))
        else:
            logger.info("MongoDB already populated.")
        mongo.db.recipes.update_many({}, {"$rename": {"CLuster": "Cluster"}})
    except Exception as e:
        logger.error("MongoDB initialization failed.")
        logger.exception(e)
'''