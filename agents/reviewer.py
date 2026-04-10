import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field
from state import BugAnalysisState

class ReviewerOutput(BaseModel):
    approved: bool = Field(description="Whether the fix plan and repro are solid")
    concerns: list[str] = Field(description="List of concerns if not approved")
    edge_cases_missed: list[str] = Field(description="List of missed edge cases")
    suggestions: str = Field(description="Suggestions for improvement")
    overall_assessment: str = Field(description="Overall review assessment")

def run(state: BugAnalysisState):
    print("--- REVIEWER AGENT ---")
    
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "reviewer.txt")
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    structured_llm = llm.with_structured_output(ReviewerOutput)
    
    repro_res_str = json.dumps(state.get("repro_result", {}), indent=2)
    fix_plan_str = json.dumps(state.get("fix_plan", {}), indent=2)
    
    context = f"""
    Reproduction Output:
    {repro_res_str}
    
    Fix Plan:
    {fix_plan_str}
    
    Please review the reproduction and fix plan. If the repro wasn't successful or the fix plan has major flaws, DO NOT approve it.
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=context)
    ]
    
    result = structured_llm.invoke(messages)
    
    return {
        "review_result": result.model_dump(),
        "messages": [f"Review complete. Approved: {result.approved}"]
    }
