import os
import json
import logging
from typing import List, Dict, Any, Tuple
from arena_agent.memory.embeddings import EmbeddingGenerator, compute_cosine_similarity

logger = logging.getLogger("arena_agent.memory.vector_store")

class LocalVectorStore:
    """
    Lightweight, JSON-backed vector store for storing and querying historical task solutions.
    """
    def __init__(self, filepath: str = "arena_agent/memory/memory_store.json"):
        self.filepath = filepath
        self.generator = EmbeddingGenerator()
        self.memory_entries: List[Dict[str, Any]] = []
        self._load_store()

    def _load_store(self):
        """Loads entries from the local JSON store if it exists."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.memory_entries = json.load(f)
                logger.info(f"[Memory] Loaded {len(self.memory_entries)} entries from {self.filepath}.")
            except Exception as e:
                logger.error(f"[Memory] Failed to load memory store: {e}")
                self.memory_entries = []
        else:
            # Ensure the directory exists
            os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
            self.memory_entries = []

    def _save_store(self):
        """Saves current memory entries back to the JSON file."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.memory_entries, f, indent=2, ensure_ascii=False)
            logger.info(f"[Memory] Saved memory store containing {len(self.memory_entries)} entries.")
        except Exception as e:
            logger.error(f"[Memory] Failed to save memory store: {e}")

    async def add_entry(self, task: str, solution: str, feedback: str = ""):
        """
        Generates embedding for the task and saves the entry.
        """
        logger.info(f"[Memory] Adding new entry for task: {task[:50]}...")
        embedding = await self.generator.get_embedding(task)
        entry = {
            "task": task,
            "solution": solution,
            "feedback": feedback,
            "embedding": embedding
        }
        self.memory_entries.append(entry)
        self._save_store()

    async def query_similar(self, query_text: str, top_k: int = 2, threshold: float = 0.5) -> List[Tuple[Dict[str, Any], float]]:
        """
        Queries the store for tasks similar to query_text using cosine similarity.
        Returns a list of tuples containing (entry, similarity_score).
        """
        logger.info(f"[Memory] Querying for similar tasks to: {query_text[:50]}...")
        if not self.memory_entries:
            return []

        query_embedding = await self.generator.get_embedding(query_text)
        scored_entries = []

        for entry in self.memory_entries:
            sim = compute_cosine_similarity(query_embedding, entry["embedding"])
            if sim >= threshold:
                scored_entries.append((entry, sim))

        # Sort by similarity in descending order
        scored_entries.sort(key=lambda x: x[1], reverse=True)
        return scored_entries[:top_k]
