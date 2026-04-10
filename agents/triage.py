import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field
from state import BugAnalysisState
from tools.file_search import search_files, read_file, list_files

class TriageOutput(BaseModel):
    symptoms: str = Field(description="Core symptoms of the bug")
    expected_behavior: str = Field(description="What should have happened")
    actual_behavior: str = Field(description="What actually happened")
    environment: str = Field(description="Environment details (OS, Runtime, etc)")
    hypotheses: list[str] = Field(description="1-3 likely hypotheses")
    severity: str = Field(description="Low/Medium/High/Critical")
    failure_surface: str = Field(description="Most likely failure surface")

def run(state: BugAnalysisState):
    print("--- TRIAGE AGENT ---")
    
    # Load prompt
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "triage.txt")
    with open(prompt_path, "r") as f:
        system_prompt = f.read()

    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    structured_llm = llm.with_structured_output(TriageOutput)
    
    # Construct context
    context = f"""
    Bug Report:
    {state.get("bug_report", "")}
    
    Repo Path (if any):
    {state.get("repo_path", "No repo provided.")}
    """
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=context)
    ]
    
    # Actually, we should bind tools if we want the agent to use them, but our implementation
    # plan says Triage can use tools. Let's just use ReAct loop or since it's just extracting from the report,
    # we don't strictly need it to search files unless we want ReAct. For this simple agent, just a structured extraction is fine.
    # To keep things robust, we just do structured output.
    
    result = structured_llm.invoke(messages)
    
    return {
        "triage_result": result.model_dump(),
        "messages": [f"Triage complete. Severity: {result.severity}, Failure surface: {result.failure_surface}"]
    }
