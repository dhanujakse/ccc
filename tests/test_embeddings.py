import unittest
import asyncio
from arena_agent.memory.embeddings import EmbeddingGenerator, compute_cosine_similarity

class TestEmbeddings(unittest.TestCase):
    def setUp(self):
        self.generator = EmbeddingGenerator()

    def test_local_pseudo_embeddings(self):
        # Even without OpenRouter keys, local embeddings should generate a valid non-empty vector
        v = self.generator._get_local_embedding("This is a simple query about agent systems.")
        self.assertEqual(len(v), 512)
        # Verify L2 normalized: sum of squares is close to 1
        sq_sum = sum(x*x for x in v)
        self.assertAlmostEqual(sq_sum, 1.0, places=4)

    def test_cosine_similarity_identicals(self):
        v1 = [1.0, 0.0, 0.0]
        v2 = [1.0, 0.0, 0.0]
        self.assertAlmostEqual(compute_cosine_similarity(v1, v2), 1.0)

    def test_cosine_similarity_orthogonals(self):
        v1 = [1.0, 0.0, 0.0]
        v2 = [0.0, 1.0, 0.0]
        self.assertAlmostEqual(compute_cosine_similarity(v1, v2), 0.0)

    def test_semantic_matching_local(self):
        text1 = "Write a python script to sort a list"
        text2 = "Create python code to sort lists"
        text3 = "Weather forecast in London tomorrow"
        
        v1 = self.generator._get_local_embedding(text1)
        v2 = self.generator._get_local_embedding(text2)
        v3 = self.generator._get_local_embedding(text3)
        
        sim12 = compute_cosine_similarity(v1, v2)
        sim13 = compute_cosine_similarity(v1, v3)
        
        # Similar tasks should have higher similarity than unrelated tasks
        self.assertGreater(sim12, sim13)

if __name__ == "__main__":
    unittest.main()
