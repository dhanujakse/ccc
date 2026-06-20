import math
import logging
import requests
from typing import List
from arena_agent.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_MODELS

logger = logging.getLogger("arena_agent.memory.embeddings")

class EmbeddingGenerator:
    """
    Generates embeddings. Uses OpenRouter/OpenAI API if key is present,
    otherwise falls back to a local Bag-of-Words/TF-IDF frequency vector representation.
    """
    def __init__(self):
        self.api_key = OPENROUTER_API_KEY
        self.use_api = bool(self.api_key)
        self.model = DEFAULT_MODELS.get("embeddings", "openai/text-embedding-3-small")

    async def get_embedding(self, text: str) -> List[float]:
        """
        Returns a list of floats representing the embedding of the text.
        """
        if not self.use_api:
            logger.info("[Embeddings] Using local fallback vectorizer.")
            return self._get_local_embedding(text)

        # Query OpenRouter embedding endpoint
        # Standard format is POST to base_url/embeddings
        url = f"{OPENROUTER_BASE_URL}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "input": text
        }

        try:
            # We do a sync request wrapped or standard requests since it is small
            # (or use asyncio, but standard requests is simple and reliable for embeddings)
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data["data"][0]["embedding"]
        except Exception as e:
            logger.error(f"[Embeddings] API call failed: {e}. Falling back to local vectorizer.")
            return self._get_local_embedding(text)

    def _get_local_embedding(self, text: str) -> List[float]:
        """
        Generates a fixed-size local pseudo-embedding using a simple word hashing trick.
        This allows offline cosine similarity calculations without external packages.
        """
        # Clean text
        words = [w.strip(".,!?\"'()").lower() for w in text.split()]
        words = [w for w in words if w and len(w) > 2]
        
        # Dimensions count (e.g. 512 dimensions for local representation)
        dims = 512
        vector = [0.0] * dims
        
        if not words:
            return vector

        # Perform simple hash-based term placement
        for word in words:
            # Simple polynomial hash code
            h = 0
            for char in word:
                h = (h * 31 + ord(char)) % dims
            vector[h] += 1.0
            
        # L2 Normalize the vector
        magnitude = math.sqrt(sum(x * x for x in vector))
        if magnitude > 0:
            vector = [x / magnitude for x in vector]
            
        return vector

def compute_cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """
    Computes cosine similarity between two vectors of the same dimension.
    """
    if len(v1) != len(v2) or not v1:
        return 0.0
        
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude1 = math.sqrt(sum(a * a for a in v1))
    magnitude2 = math.sqrt(sum(b * b for b in v2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
        
    return dot_product / (magnitude1 * magnitude2)
