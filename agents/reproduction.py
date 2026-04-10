import os
import re
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from state import BugAnalysisState
from tools.file_search import read_file, search_files, list_files
from tools.code_executor import execute_script

MAX_REPRO_ATTEMPTS = 3

def run(state: BugAnalysisState):
    print("--- REPRODUCTION AGENT ---")

    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "reproduction.txt")
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    tools = [read_file, search_files, list_files, execute_script]

    agent = create_react_agent(llm, tools)

    triage_str = json.dumps(state.get("triage_result", {}), indent=2)
    log_analysis_str = json.dumps(state.get("log_analysis", {}), indent=2)
    repo_path = state.get("repo_path", "")

    ctx = f"""
Triage Result:
{triage_str}

Log Analysis:
{log_analysis_str}

Repo Path: {repo_path}

INSTRUCTIONS:
Step 1: Use list_files on the repo path to discover the project structure.
Step 2: Use read_file on the key source files (especially models, data classes, and the buggy module) to understand the EXACT class constructors and function signatures.
Step 3: Write a minimal Python script that imports REAL classes from the repo (via sys.path.insert) and triggers the EXACT bug described in the triage/log analysis. Include an assertion that shows the wrong value vs expected value.
Step 4: Use execute_script to test your script. If it fails due to import errors or wrong constructor args, go back to Step 2, re-read the source, fix the script, and retry. You have {MAX_REPRO_ATTEMPTS} attempts.
Step 5: Once you have a script that reproduces the actual bug (not just any crash), output the final JSON.

Your FINAL response MUST be a raw JSON object (no markdown code blocks).
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=ctx)
    ]

    result = agent.invoke({"messages": messages})

    # Extract JSON from the last message
    final_output = result["messages"][-1].content

    json_match = re.search(r'\{.*\}', final_output, re.DOTALL)

    repro_script_code = ""
    repro_success = False
    repro_output = ""
    is_minimal = False

    if json_match:
        try:
            parsed = json.loads(json_match.group(0))
            repro_script_code = parsed.get("repro_script_code", "")
            repro_success = parsed.get("repro_success", False)
            repro_output = parsed.get("repro_output", "")
            is_minimal = parsed.get("is_minimal", False)
        except json.JSONDecodeError:
            # If the final message wasn't valid JSON, try to salvage
            repro_output = final_output[:500]

    repro_res = {
        "success": repro_success,
        "output": repro_output,
        "is_minimal": is_minimal
    }

    return {
        "repro_script": repro_script_code,
        "repro_result": repro_res,
        "messages": [f"Repro script generation complete. Success: {repro_success}"]
    }
