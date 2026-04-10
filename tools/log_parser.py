import os
import re
from langchain_core.tools import tool

@tool
def extract_stack_traces(log_text: str) -> str:
    """Extracts Python or general stack traces from log text."""
    # Simple regex to catch Tracebacks
    tracebacks = []
    current_tb = []
    in_tb = False
    
    for line in log_text.splitlines():
        if "Traceback (most recent call last)" in line:
            in_tb = True
            current_tb.append(line)
        elif in_tb:
            if line.startswith(" ") or line.startswith("\t"):
                current_tb.append(line)
            elif re.match(r'^[a-zA-Z0-9_.]+Error:', line) or re.match(r'^[a-zA-Z0-9_.]+Exception:', line):
                current_tb.append(line)
                tracebacks.append("\n".join(current_tb))
                current_tb = []
                in_tb = False
            else:
                tracebacks.append("\n".join(current_tb))
                current_tb = []
                in_tb = False
                
    if not tracebacks:
        return "No stack traces found."
    return "\n\n".join(tracebacks)

@tool
def extract_error_lines(log_text: str) -> str:
    """Extracts raw lines containing 'ERROR', 'CRITICAL', or 'Exception' from logs."""
    errors = []
    for i, line in enumerate(log_text.splitlines()):
        if re.search(r'(ERROR|CRITICAL|Exception)', line, re.IGNORECASE):
            errors.append(f"Line {i+1}: {line.strip()}")
    
    if not errors:
        return "No explicit error lines found."
    out = "\n".join(errors)
    return out[:5000] + ("..." if len(out) > 5000 else "")
