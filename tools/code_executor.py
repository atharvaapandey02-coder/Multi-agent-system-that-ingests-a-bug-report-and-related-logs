import os
import subprocess
import tempfile
from langchain_core.tools import tool

@tool
def execute_script(code: str, filename: str = "temp_script.py") -> str:
    """
    Executes Python script code in an isolated temporary directory.
    Returns the stdout and stderr or error trace.
    Useful for running minimal reproduction scripts.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, filename)
        with open(file_path, "w") as f:
            f.write(code)
            
        try:
            result = subprocess.run(
                ["python", file_path],
                capture_output=True,
                text=True,
                timeout=30,
                cwd=temp_dir
            )
            out = f"Exit code: {result.returncode}\n"
            out += f"STDOUT:\n{result.stdout}\n"
            out += f"STDERR:\n{result.stderr}\n"
            return out[:5000] + ("..." if len(out) > 5000 else "")
        except subprocess.TimeoutExpired:
            return "Error: Script execution timed out after 30 seconds."
        except Exception as e:
            return f"Error executing script: {str(e)}"

@tool
def run_pytest(test_path: str, repo_path: str = None) -> str:
    """
    Runs pytest on the specified test file path.
    You can specify a repo_path as the working directory.
    """
    cwd = repo_path if repo_path and os.path.isdir(repo_path) else None
    if not os.path.isfile(test_path) and not (cwd and os.path.isfile(os.path.join(cwd, test_path))):
        return f"Error: Test path {test_path} not found."
        
    try:
        # Avoid hanging on interactive prompts in warnings
        cmd = ["pytest", test_path, "-v", "--tb=short"]
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=cwd
        )
        out = f"Exit code: {result.returncode}\n"
        out += f"STDOUT:\n{result.stdout}\n"
        out += f"STDERR:\n{result.stderr}\n"
        return out[:5000] + ("..." if len(out) > 5000 else "")
    except subprocess.TimeoutExpired:
        return "Error: Pytest execution timed out after 30 seconds."
    except Exception as e:
        return f"Error running pytest: {str(e)}"
