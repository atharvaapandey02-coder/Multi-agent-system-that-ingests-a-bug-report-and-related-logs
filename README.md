# Multi-Agent Bug Analysis System

An automated triage and debugging assistant that orchestrates specialized AI agents to analyze bug reports, examine logs, construct minimum reproducible test scripts, and propose fix plans.

Powered by **LangGraph** and the **Groq API** (`llama-3.3-70b-versatile`).

## Agent Architecture

This uses an event-driven hub-and-spoke graph built on LangGraph 1.1.6.

1. **Triage Agent**: Parses the bug report and extracts symptoms and environment information.
2. **Log Analyst**: Parses raw logs into stack traces and error signatures.
3. **Reproduction Agent**: Injects the context into an isolated coding loop to draft and run a Python script until it verifies the same error exists.
4. **Fix Planner**: Uses evidence from the repo and output from the Reproduction test to propose an impact analysis and patch.
5. **Reviewer/Critic Agent**: Verifies the plan and conditionally sends the orchestrator back for a revision if the reproduction or patch plan are incorrect.

## Setup Instructions

1. **Install uv** (the extremely fast Python package manager if you haven't already):
   ```bash
   pip install uv
   ```

2. **Install Dependencies**:
   This project uses `uv` for dependency management.
   ```bash
   uv sync
   # OR
   uv pip install -r requirements.txt
   ```
   *Note: If you run natively, just use `uv` which already prepared the `pyproject.toml` or `uv init`.*

3. **Configure Environment Variables**:
   Copy the example environment file and add your Groq API key.
   ```bash
   cp .env.example .env
   # Edit .env and insert your GROQ_API_KEY
   ```

## Running the Application

This repository comes with a sample bug scenario out-of-the-box (`sample_input/`).
To run it, use the CLI:

```bash
uv run python main.py \
  --bug-report sample_input/bug_report.md \
  --logs sample_input/logs.txt \
  --repo sample_input/mini_repo \
  --output-dir output
```

### Outputs & Traceability
- **Traceability**: All agent hops and LLM reasoning steps stream to `stdout` via `logging.INFO`.
- **Structured Report**: The final root-cause, patch plan, and triage details will be written to `output/analysis_report.json`.
- **Reproduction**: The minimal runnable python script written by the agents will be exported to `output/repro_script.py`. Run it via `python output/repro_script.py` to see the reproduced failure.
