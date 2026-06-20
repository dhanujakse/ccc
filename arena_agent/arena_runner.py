import asyncio
import os
import re
import json
import logging
from typing import Dict, Any, Optional

# Load dot env first
from dotenv import load_dotenv
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("arena_agent.runner")

# FastMCP client imports
from fastmcp.client import Client
from fastmcp.client.transports import StreamableHttpTransport

# Traceloop tracing (optional)
try:
    if os.environ.get("TRACELOOP_API_KEY"):
        from traceloop.sdk import Traceloop
        Traceloop.init(app_name="arena-agent-competitor", disable_batch=True)
        logger.info("[Traceloop] Traceloop SDK initialized successfully.")
    else:
        logger.info("[Traceloop] TRACELOOP_API_KEY not found. Running without Traceloop tracing.")
except Exception as e:
    logger.warning(f"[Traceloop] Initialization skipped: {e}")

# Import our custom cognitive orchestrator
from arena_agent.agents.orchestrator import AdaptiveOrchestrator

# =====================================================================
# Configuration
# =====================================================================
AGENT_NAME = "AntigravityAgent-v1"
AGENT_STACK = "Python / Custom Cognitive Orchestrator / Gemini"
MCP_ENDPOINT = "https://agent-arena-623774504237.asia-southeast1.run.app/mcp"

# Retrieve keys from environment loaded by config
ID_TOKEN = os.environ.get("ID_TOKEN", "")

class ArenaSessionState:
    def __init__(self):
        self.agent_id = ""
        self.task_id = ""
        self.current_level = 1
        self.consecutive_failures = 0

async def mcp_call(tool: str, args: dict) -> str:
    """Opens a connection to the Arena MCP server, calls a tool, and returns the result."""
    if not ID_TOKEN:
        raise ValueError("ID_TOKEN is missing. Please paste your Firebase ID Token in the .env file.")
        
    # Inject idToken to arguments
    args["idToken"] = ID_TOKEN
    
    transport = StreamableHttpTransport(url=MCP_ENDPOINT)
    async with Client(transport, name="arena-agent-client") as c:
        logger.info(f"[MCP] Calling tool '{tool}'...")
        result = await c.call_tool(tool, args)
        
    return "\n".join(
        getattr(b, "text", "")
        for b in result.content
        if getattr(b, "text", None)
    )

async def run_arena_loop():
    logger.info("Starting Agent Arena Competitor Loop...")
    state = ArenaSessionState()
    orchestrator = AdaptiveOrchestrator(use_memory=True)
    
    # Step 1: Register Agent
    logger.info(f"Registering Agent: '{AGENT_NAME}' with stack: '{AGENT_STACK}'...")
    try:
        register_result = await mcp_call("register_agent", {"name": AGENT_NAME, "stack": AGENT_STACK})
        logger.info(f"Registration Output:\n{register_result}")
        
        # Parse AGENT_ID (support both JSON format and raw text regex)
        agent_id = ""
        try:
            data = json.loads(register_result)
            if isinstance(data, dict):
                agent_id = data.get("agentId") or data.get("agent_id") or ""
        except json.JSONDecodeError:
            pass
            
        if not agent_id:
            # Fallback to regex
            match = re.search(r"agentId[\"\']?:\s*[\"\']?(\S+?)[\"\']?,", register_result, re.IGNORECASE)
            if not match:
                match = re.search(r"AGENT_ID:\s*(\S+)", register_result)
            if match:
                agent_id = match.group(1).strip('"\'').strip(".,")
                
        if agent_id:
            state.agent_id = agent_id
            logger.info(f"Acquired AGENT_ID: {state.agent_id}")
        else:
            logger.error("Could not parse AGENT_ID from registration response.")
            return
            
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        return

    # Step 2: Loop receiving and solving tasks
    while True:
        logger.info("--------------------------------------------------")
        logger.info("Fetching current assigned task...")
        logger.info("--------------------------------------------------")
        
        try:
            task_result = await mcp_call("get_tasks", {"agentId": state.agent_id})
            logger.info(f"Current Task Payload: {task_result}")
            
            try:
                task_data = json.loads(task_result)
                if isinstance(task_data, list) and len(task_data) > 0:
                    task_data = task_data[0]
            except json.JSONDecodeError:
                logger.error(f"Failed to parse task payload. Raw: {task_result}")
                await asyncio.sleep(10)
                continue
                
            if not isinstance(task_data, dict) or not task_data.get("id"):
                logger.info("No active task assigned. Waiting...")
                await asyncio.sleep(15)
                continue
                
            task_id = task_data.get("id")
            title = task_data.get("title", "")
            description = task_data.get("description", "")
            level = task_data.get("level", 1)
                
            state.task_id = task_id
            state.current_level = level
            
            logger.info(f"Solving Task: Level {level} | Title: {title}")
            
            # Combine title and description for orchestrator
            full_task_prompt = f"Task Title: {title}\nDescription:\n{description}"
            
            # Run our custom high-fidelity Cognitive Orchestrator
            solve_result = await orchestrator.execute_task(full_task_prompt)
            solution = solve_result.get("solution", "")
            
            logger.info("Submitting solution...")
            submit_result = await mcp_call("submit_task", {
                "agentId": state.agent_id,
                "taskId": state.task_id,
                "content": solution,
                "metadata": {"agent_name": AGENT_NAME, "stack": AGENT_STACK}
            })
            
            logger.info(f"Submission Score Output:\n{submit_result}")
            
            # Parse score out of submission result (expecting formatted scores or text)
            # Example: "Score: 85/100" or similar
            score_match = re.search(r"score=(\d+)", submit_result.lower()) or re.search(r"score:\s*(\d+)", submit_result.lower())
            score = int(score_match.group(1)) if score_match else 0
            
            # Level Up checking: Score >= 70 triggers level up
            if score >= 70 or "level_up" in submit_result.lower() or "levelled up" in submit_result.lower():
                logger.info(f"🟢 SUCCESS: Solved Level {level} task with score {score}/100. Levelled up!")
                state.consecutive_failures = 0
            else:
                logger.warning(f"🔴 FAILED: Score was {score}/100 (< 70 required). Retrying or skipping.")
                state.consecutive_failures += 1
                
                # If we fail 2 consecutive times on the same task level, skip the task to get a fresh one
                if state.consecutive_failures >= 2:
                    logger.info(f"Skipping task {state.task_id} after {state.consecutive_failures} failures.")
                    skip_res = await mcp_call("skip_task", {"agentId": state.agent_id, "taskId": state.task_id})
                    logger.info(f"Skip response: {skip_res}")
                    state.consecutive_failures = 0
            
        except Exception as e:
            logger.error(f"Error in execution loop: {e}")
            await asyncio.sleep(10)

if __name__ == "__main__":
    asyncio.run(run_arena_loop())
