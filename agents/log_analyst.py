import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field
from state import BugAnalysisState
from tools.log_parser import extract_stack_traces, extract_error_lines

class LogAnalystOutput(BaseModel):
    stack_traces: list[str] = Field(description="List of extracted stack traces")
    error_signatures: list[str] = Field(description="Key error signatures")
    anomalies: list[str] = Field(description="Noted anomalies in logs")
    correlations: str = Field(description="Correlations between errors and actions")
    key_evidence: str = Field(description="The most important piece of log evidence")

def run(state: BugAnalysisState):
    print("--- LOG ANALYST AGENT ---")
    
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "log_analyst.txt")
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    structured_llm = llm.with_structured_output(LogAnalystOutput)
    
    # We can pre-process logs with our tools directly to save tokens
    logs = state.get("logs", "")
    traces = extract_stack_traces.invoke({"log_text": logs})
    errors = extract_error_lines.invoke({"log_text": logs})
    
    context = f"""
    Raw Logs (Truncated to 10k chars):
    {logs[:10000]}
    
    Extracted Traces Tool Output:
    {traces}
    
    Extracted Errors Tool Output:
    {errors}
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=context)
    ]
    
    result = structured_llm.invoke(messages)
    
    return {
        "log_analysis": result.model_dump(),
        "messages": [f"Log analysis complete. Found {len(result.stack_traces)} traces."]
    }
