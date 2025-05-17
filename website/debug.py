'''import numpy as np
from . import recipes_data
embeddings = np.vstack(recipes_data["SBERT_Embeddings"].values)
unique_embeddings = np.unique(embeddings, axis=0)
print(f"Original embeddings: {len(embeddings)}, Unique embeddings: {len(unique_embeddings)}")'''
