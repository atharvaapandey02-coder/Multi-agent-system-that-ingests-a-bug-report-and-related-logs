import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field
from state import BugAnalysisState

class FixPlannerOutput(BaseModel):
    root_cause_hypothesis: str = Field(description="The proposed root cause")
    confidence: str = Field(description="High, Medium, or Low")
    patch_approach: str = Field(description="Conceptual approach to fixing the bug")
    files_impacted: list[str] = Field(description="Exact files that need to be changed")
    risks: str = Field(description="Any risks associated with the change")
    validation_plan: str = Field(description="How to verify the fix works")
    open_questions: str = Field(description="Any open questions")

def run(state: BugAnalysisState):
    print("--- FIX PLANNER AGENT ---")
    
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "fix_planner.txt")
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    structured_llm = llm.with_structured_output(FixPlannerOutput)
    
    triage_str = json.dumps(state.get("triage_result", {}), indent=2)
    log_analysis_str = json.dumps(state.get("log_analysis", {}), indent=2)
    repro_res_str = json.dumps(state.get("repro_result", {}), indent=2)
    
    context = f"""
    Triage Result:
    {triage_str}
    
    Log Analysis:
    {log_analysis_str}
    
    Reproduction Output:
    {repro_res_str}
    
    Reproduction Script Code:
    {state.get("repro_script", "")}
    
    Provide your root cause analysis and patch plan based on this evidence.
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=context)
    ]
    
    result = structured_llm.invoke(messages)
    
    return {
        "fix_plan": result.model_dump(),
        "messages": [f"Fix plan complete. Root cause hypothesis: {result.root_cause_hypothesis[:100]}..."]
    }
