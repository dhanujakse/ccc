import sys
import subprocess
import tempfile
import os
import logging
from typing import Dict, Any

logger = logging.getLogger("arena_agent.tools.code_runner")

def execute_code(code: str, language: str = "python") -> Dict[str, Any]:
    """
    Executes a block of code (Python, TypeScript, JavaScript, Bash) in a separate subprocess and captures output.
    """
    lang = language.lower().strip()
    logger.info(f"[CodeRunner] Running generated {lang} code...")
    
    # Create a temporary directory in the current directory or workspace to ensure visibility
    temp_dir = os.path.join(os.getcwd(), "temp_runs")
    os.makedirs(temp_dir, exist_ok=True)
    
    # Resolve file extension and command parameters
    extension = ".py"
    if lang == "typescript" or lang == "ts":
        extension = ".ts"
    elif lang == "javascript" or lang == "js":
        extension = ".js"
    elif lang == "bash" or lang == "sh" or lang == "shell":
        extension = ".bat" if os.name == "nt" else ".sh"
    
    fd, temp_file_path = tempfile.mkstemp(suffix=extension, dir=temp_dir)
    os.close(fd)
    
    # Prepare environment variables
    env = os.environ.copy()
    if lang == "typescript" or lang == "ts":
        # Force ts-node to compile to CommonJS and ignore deprecated moduleResolution warnings
        env["TS_NODE_COMPILER_OPTIONS"] = '{"module":"commonjs","moduleResolution":"node","ignoreDeprecations":"6.0"}'
        env["TS_NODE_TRANSPILE_ONLY"] = "true"
    
    try:
        with open(temp_file_path, "w", encoding="utf-8") as f:
            f.write(code)
            
        # Determine command execution
        if lang == "python" or extension == ".py":
            cmd = [sys.executable, temp_file_path]
            shell = False
        elif lang == "typescript" or extension == ".ts":
            # Pass --transpile-only flag explicitly to avoid compilation checks
            cmd = ["npx", "ts-node", "--transpile-only", temp_file_path]
            shell = True if os.name == "nt" else False
        elif lang == "javascript" or extension == ".js":
            cmd = ["node", temp_file_path]
            shell = False
        elif lang == "bash" or lang == "sh" or lang == "shell":
            if os.name == "nt":
                cmd = [temp_file_path]
                shell = True
            else:
                cmd = ["bash", temp_file_path]
                shell = False
        else:
            # Fallback to python execution
            cmd = [sys.executable, temp_file_path]
            shell = False

        logger.info(f"[CodeRunner] Executing: {cmd} (shell={shell})")
        
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            shell=shell,
            env=env,
            timeout=30  # 30-second timeout limit to prevent infinite loops
        )
        
        return {
            "success": result.returncode == 0,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
        
    except subprocess.TimeoutExpired as e:
        logger.error("[CodeRunner] Execution timed out after 30 seconds.")
        return {
            "success": False,
            "exit_code": -1,
            "stdout": e.stdout or "",
            "stderr": "TimeoutExpired: The script execution exceeded the 30-second limit."
        }
    except Exception as e:
        logger.error(f"[CodeRunner] Unexpected error running code: {e}")
        return {
            "success": False,
            "exit_code": -2,
            "stdout": "",
            "stderr": f"Runner Error: {str(e)}"
        }
    finally:
        # Clean up temporary file
        try:
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
        except Exception as e:
            logger.warning(f"[CodeRunner] Failed to clean up temp file {temp_file_path}: {e}")
