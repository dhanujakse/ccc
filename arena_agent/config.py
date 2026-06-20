import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load variables from .env file if present
load_dotenv()

# =====================================================================
# API Keys & Endpoints
# =====================================================================
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY", "")
GOOGLE_SEARCH_API_KEY = os.environ.get("GOOGLE_SEARCH_API_KEY", "")
GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID", "")
FIRECRAWL_API_KEY = os.environ.get("FIRECRAWL_API_KEY", "")

# =====================================================================
# Model Selection Configuration
# =====================================================================
# We default to fast/cost-effective models that can perform well, 
# but they are fully configurable via env or direct variable assignment.
DEFAULT_MODELS = {
    # Phase 0: Cheap model for classification & budget allocation
    "evaluation": os.environ.get("MODEL_EVALUATION", "openrouter/free"),
    
    # Planning: Good structuring model
    "planning": os.environ.get("MODEL_PLANNING", "openrouter/free"),
    
    # Research: Fast reasoning/synthesis model
    "research": os.environ.get("MODEL_RESEARCH", "openrouter/free"),
    
    # Reasoning: Heavy logic, chain-of-thought, or math
    "reasoning": os.environ.get("MODEL_REASONING", "openrouter/free"),
    
    # Coding: High-performance coding model
    "coding": os.environ.get("MODEL_CODING", "openrouter/free"),
    
    # Reflection: Targeted correction model
    "reflection": os.environ.get("MODEL_REFLECTION", "openrouter/free"),
    
    # Judge: High-fidelity reasoning model for verification & grading
    "judge": os.environ.get("MODEL_JUDGE", "openrouter/free"),
    
    # Embedding Model (used for vector store)
    "embeddings": os.environ.get("MODEL_EMBEDDINGS", "openai/text-embedding-3-small")
}

# =====================================================================
# Confidence & Optimization Settings
# =====================================================================
DEFAULT_CONFIDENCE_THRESHOLD = 0.85
MAX_STEPS = 15

# Default budgets per complexity class
BUDGETS = {
    "easy": {
        "token_limit": 10000,
        "max_reflection_loops": 1,
        "use_search": False,
        "use_reasoning": False
    },
    "medium": {
        "token_limit": 50000,
        "max_reflection_loops": 2,
        "use_search": True,
        "use_reasoning": True
    },
    "hard": {
        "token_limit": 150000,
        "max_reflection_loops": 4,
        "use_search": True,
        "use_reasoning": True
    }
}
