import unittest
import asyncio
import os
from arena_agent.agents.orchestrator import AdaptiveOrchestrator

class TestOrchestrator(unittest.TestCase):
    def test_simulated_execution_flow(self):
        # We ensure memory file uses a temp location to avoid breaking user records
        temp_mem_path = "arena_agent/memory/temp_test_memory_store.json"
        
        async def run_test():
            orchestrator = AdaptiveOrchestrator(use_memory=True)
            orchestrator.memory.filepath = temp_mem_path
            orchestrator.memory._load_store()
            
            task = "Write a python script that prints the sum of two integers 3 and 7."
            result = await orchestrator.execute_task(task)
            
            # Check results
            self.assertTrue(result["success"])
            self.assertIn("solution", result)
            self.assertIsNotNone(result["tokens_used"])
            
            # Check if memory has saved the task
            self.assertGreater(len(orchestrator.memory.memory_entries), 0)
            self.assertEqual(orchestrator.memory.memory_entries[0]["task"], task)
            
        asyncio.run(run_test())
        
        # Clean up temp memory file if it was created
        if os.path.exists(temp_mem_path):
            try:
                os.remove(temp_mem_path)
            except Exception:
                pass

if __name__ == "__main__":
    unittest.main()
