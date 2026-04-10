import operator
from typing import TypedDict, Annotated, Any, Dict, List

class BugAnalysisState(TypedDict):
    """
    Shared state for the multi-agent bug analysis system.
    """
    # Inputs
    bug_report: str
    logs: str
    repo_path: str | None
    
    # Agent Outputs
    triage_result: Dict[str, Any]
    log_analysis: Dict[str, Any]
    repro_script: str
    repro_result: Dict[str, Any]
    fix_plan: Dict[str, Any]
    review_result: Dict[str, Any]
    
    # Graph Control
    iteration_count: int
    
    # Trace (lists of human/AI messages or custom traces)
    messages: Annotated[List[str], operator.add]
