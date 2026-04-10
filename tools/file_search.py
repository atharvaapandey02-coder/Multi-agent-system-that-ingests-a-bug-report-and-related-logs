import os
import glob
import subprocess
from langchain_core.tools import tool

@tool
def search_files(pattern: str, path: str) -> str:
    """Searches for a regex pattern within files in a given path (grep-like)."""
    if not os.path.isdir(path):
        return f"Error: {path} is not a valid directory."
    try:
        # We use git grep if it's a git repo, otherwise grep -rn
        cmd = ["grep", "-rnI", pattern, path]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        out = result.stdout.strip()
        if not out:
            return "No matches found."
        # Limit output length to avoid context explosion
        return out[:5000] + ("..." if len(out) > 5000 else "")
    except Exception as e:
        return f"Error searching files: {str(e)}"

@tool
def list_files(path: str) -> str:
    """Lists files in a directory."""
    if not os.path.exists(path):
         return f"Error: {path} does not exist."
    try:
        result = subprocess.run(["find", path, "-type", "f", "-not", "-path", "*/.git/*"], capture_output=True, text=True, timeout=10)
        out = result.stdout.strip()
        if not out:
             return "Directory is empty."
        return out[:5000] + ("..." if len(out) > 5000 else "")
    except Exception as e:
        return f"Error listing files: {str(e)}"

@tool
def read_file(filepath: str) -> str:
    """Reads the contents of a specific file."""
    if not os.path.isfile(filepath):
         return f"Error: {filepath} is not a valid file."
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            # Safety limit
            if len(content) > 20000:
                return content[:20000] + "\n...[TRUNCATED]"
            return content
    except Exception as e:
        return f"Error reading file: {str(e)}"
