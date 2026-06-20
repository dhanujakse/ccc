import argparse
import asyncio
import logging
import sys
from typing import Dict, Any
from arena_agent.agents.orchestrator import AdaptiveOrchestrator

def setup_logging():
    """Configures structured logs printing to stderr for visibility in Arena console."""
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    
    handler = logging.StreamHandler(sys.stderr)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    handler.setFormatter(formatter)
    root.addHandler(handler)

async def main_async(task: str, use_memory: bool) -> Dict[str, Any]:
    orchestrator = AdaptiveOrchestrator(use_memory=use_memory)
    result = await orchestrator.execute_task(task)
    return result

def main():
    setup_logging()
    
    parser = argparse.ArgumentParser(description="Arena Autonomous Agent CLI")
    parser.add_argument(
        "--task",
        type=str,
        required=True,
        help="The problem/task statement to be solved."
    )
    parser.add_argument(
        "--no-memory",
        action="store_true",
        help="Disable historical memory checks and persistence."
    )
    
    args = parser.parse_args()
    
    logger = logging.getLogger("arena_agent.main")
    logger.info("Initializing Agent Framework...")
    
    try:
        # Run async event loop
        result = asyncio.run(main_async(args.task, not args.no_memory))
        
        print("\n==================================================")
        print("AGENT DECISION / SOLUTION SUBMISSION:")
        print("==================================================")
        print(result.get("solution"))
        print("==================================================")
        print("METRIC SUMMARY:")
        print(f"Tokens Consumed: {result.get('tokens_used', {})}")
        print(f"Bypassed via memory: {result.get('bypassed_via_memory')}")
        print("==================================================")
        
    except KeyboardInterrupt:
        logger.info("Execution interrupted by user.")
        sys.exit(1)
    except Exception as e:
        logger.exception("An unhandled exception occurred during agent execution:")
        sys.exit(1)

if __name__ == "__main__":
    main()
