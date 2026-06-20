import os
import json
import urllib.request
import urllib.error

# =====================================================================
# Configuration
# =====================================================================
# Set this to True to use your local model server (Ollama, LM Studio, etc.)
# Set to False to use the official OpenRouter API.
USE_LOCAL_MODEL = True

# Local model server configurations
LOCAL_BASE_URL = "http://localhost:1234/v1/chat/completions"  # Default for LM Studio
# For Ollama (standard OpenAI compatible endpoint): "http://localhost:11434/v1/chat/completions"
LOCAL_MODEL_NAME = "local-model"  # Name of your local model

# OpenRouter configurations
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL_NAME = "meta-llama/llama-3-8b-instruct:free"

# =====================================================================
# Request Logic
# =====================================================================
def get_client_config():
    """
    Determines the API endpoint, headers, and model based on settings and environment.
    """
    if USE_LOCAL_MODEL:
        print("[Info] Configuring request for Local Model Server...")
        url = LOCAL_BASE_URL
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer not-needed"  # Local servers typically don't require valid keys
        }
        model = LOCAL_MODEL_NAME
    else:
        print("[Info] Configuring request for OpenRouter Cloud...")
        url = OPENROUTER_BASE_URL
        api_key = os.environ.get("OPENROUTER_API_KEY")
        
        if not api_key:
            print("[Warning] OPENROUTER_API_KEY environment variable not found.")
            print("[Warning] Please set OPENROUTER_API_KEY or update the key below.")
            api_key = "YOUR_OPENROUTER_API_KEY"
            
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "http://localhost:3000",  # Optional: site URL for OpenRouter analytics
            "X-Title": "Local Python Agent"            # Optional: site title for OpenRouter analytics
        }
        model = OPENROUTER_MODEL_NAME

    return url, headers, model

def ask_ai(prompt: str) -> str:
    """
    Sends a chat completion request to the configured API endpoint.
    """
    url, headers, model = get_client_config()
    
    # Payload structured according to OpenAI chat completions specification
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    
    try:
        print(f"[Sending] Endpoint: {url} | Model: {model}")
        with urllib.request.urlopen(req) as response:
            response_data = response.read().decode("utf-8")
            response_json = json.loads(response_data)
            
            # Extract content from response
            choices = response_json.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "")
            else:
                return f"Unexpected response format: {response_json}"
                
    except urllib.error.HTTPError as e:
        error_message = e.read().decode("utf-8")
        return f"HTTP Error {e.code}: {e.reason}\nDetails: {error_message}"
    except urllib.error.URLError as e:
        return f"Connection Error: Failed to reach the server. Reason: {e.reason}"
    except Exception as e:
        return f"Unexpected error occurred: {str(e)}"

# =====================================================================
# Main Execution
# =====================================================================
if __name__ == "__main__":
    test_prompt = "Explain quantum computing in one simple sentence."
    print("--------------------------------------------------")
    print(f"Prompt: {test_prompt}")
    print("--------------------------------------------------")
    
    response = ask_ai(test_prompt)
    
    print("\n--------------------------------------------------")
    print("Response:")
    print("--------------------------------------------------")
    print(response)
    print("--------------------------------------------------")
