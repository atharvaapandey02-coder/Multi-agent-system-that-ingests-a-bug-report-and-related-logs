import os
import time
import argparse
import json
import logging
from dotenv import load_dotenv

# Delay between agent nodes to respect Groq API rate limits
API_COOLDOWN_SECONDS = 2

from langgraph.graph import StateGraph, END
from state import BugAnalysisState

from agents import triage, log_analyst, reproduction, fix_planner, reviewer

# Configure logging for traceability
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def parse_inputs_node(state: BugAnalysisState):
    logger.info("Node: parse_inputs")
    # State is already initialized by CLI, just tracking progress
    return {"iteration_count": 0}

def triage_node(state: BugAnalysisState):
    logger.info("Node: triage_agent")
    time.sleep(API_COOLDOWN_SECONDS)
    return triage.run(state)

def log_analyst_node(state: BugAnalysisState):
    logger.info("Node: log_analyst_agent")
    time.sleep(API_COOLDOWN_SECONDS)
    return log_analyst.run(state)

def reproduction_node(state: BugAnalysisState):
    logger.info("Node: reproduction_agent")
    time.sleep(API_COOLDOWN_SECONDS)
    return reproduction.run(state)

def fix_planner_node(state: BugAnalysisState):
    logger.info("Node: fix_planner_agent")
    time.sleep(API_COOLDOWN_SECONDS)
    return fix_planner.run(state)

def reviewer_node(state: BugAnalysisState):
    logger.info("Node: reviewer_agent")
    time.sleep(API_COOLDOWN_SECONDS)
    result = reviewer.run(state)
    result["iteration_count"] = state.get("iteration_count", 0) + 1
    return result

def review_condition(state: BugAnalysisState):
    """Conditional edge logic after reviewer."""
    approved = state.get("review_result", {}).get("approved", False)
    iteration = state.get("iteration_count", 0)
    
    if approved or iteration >= 2:
        return "generate_output"
    else:
        return "fix_planner_agent"

def generate_output_node(state: BugAnalysisState):
    logger.info("Node: generate_output_node")
    return {} # LangGraph TypedDict handles it

def build_graph():
    graph = StateGraph(BugAnalysisState)
    
    # Add nodes
    graph.add_node("parse_inputs", parse_inputs_node)
    graph.add_node("triage_agent", triage_node)
    graph.add_node("log_analyst_agent", log_analyst_node)
    graph.add_node("reproduction_agent", reproduction_node)
    graph.add_node("fix_planner_agent", fix_planner_node)
    graph.add_node("reviewer_agent", reviewer_node)
    graph.add_node("generate_output", generate_output_node)
    
    # Add edges
    graph.set_entry_point("parse_inputs")
    graph.add_edge("parse_inputs", "triage_agent")
    graph.add_edge("triage_agent", "log_analyst_agent")
    graph.add_edge("log_analyst_agent", "reproduction_agent")
    graph.add_edge("reproduction_agent", "fix_planner_agent")
    graph.add_edge("fix_planner_agent", "reviewer_agent")
    
    # Conditional edge from reviewer
    graph.add_conditional_edges(
        "reviewer_agent",
        review_condition,
        {
            "generate_output": "generate_output",
            "fix_planner_agent": "fix_planner_agent"
        }
    )
    
    graph.add_edge("generate_output", END)
    
    return graph.compile()


def main():
    load_dotenv()
    
    if not os.environ.get("GROQ_API_KEY"):
        print("ERROR: GROQ_API_KEY is not set in environment or .env file.")
        exit(1)
        
    parser = argparse.ArgumentParser(description="Multi-Agent Bug Analysis System")
    parser.add_argument("--bug-report", required=True, help="Path to bug report markdown/json file")
    parser.add_argument("--logs", required=True, help="Path to logs file")
    parser.add_argument("--repo", required=False, help="Path to arbitrary repo (optional)", default=None)
    parser.add_argument("--output-dir", required=True, help="Directory to store outputs")
    
    args = parser.parse_args()
    
    # Read files
    try:
        with open(args.bug_report, "r") as f:
            bug_report_content = f.read()
        with open(args.logs, "r") as f:
            logs_content = f.read()
    except Exception as e:
        print(f"Error reading input files: {e}")
        exit(1)
        
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Initialize state
    initial_state = {
        "bug_report": bug_report_content,
        "logs": logs_content,
        "repo_path": os.path.abspath(args.repo) if args.repo else None,
        "iteration_count": 0,
        "messages": []
    }
    
    app = build_graph()
    
    logger.info("Starting Multi-Agent Workflow...")
    
    # Execute graph
    final_state = app.invoke(initial_state)
    
    # Save outputs
    # 1. Final JSON report
    report_path = os.path.join(args.output_dir, "analysis_report.json")
    
    out = {
        "bug_summary": final_state.get("triage_result", {}),
        "evidence": final_state.get("log_analysis", {}),
        "repro_steps_and_artifact": {
            "repro_script_code": final_state.get("repro_script", ""),
            "repro_result": final_state.get("repro_result", {})
        },
        "root_cause_hypothesis": final_state.get("fix_plan", {}).get("root_cause_hypothesis", ""),
        "confidence": final_state.get("fix_plan", {}).get("confidence", ""),
        "patch_plan": {
            "files_impacted": final_state.get("fix_plan", {}).get("files_impacted", []),
            "approach": final_state.get("fix_plan", {}).get("patch_approach", ""),
            "risks": final_state.get("fix_plan", {}).get("risks", "")
        },
        "validation_plan": final_state.get("fix_plan", {}).get("validation_plan", ""),
        "open_questions": final_state.get("fix_plan", {}).get("open_questions", ""),
        "review": final_state.get("review_result", {})
    }
    
    with open(report_path, "w") as f:
        json.dump(out, f, indent=2)
        
    # 2. Save Repro Script
    repro_path = os.path.join(args.output_dir, "repro_script.py")
    with open(repro_path, "w") as f:
        f.write(final_state.get("repro_script", "# No repro script generated."))
        
    logger.info(f"Workflow Complete! Outputs saved to {args.output_dir}")

if __name__ == "__main__":
    main()
