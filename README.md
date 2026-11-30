# Autonomous IT Incident Triage Multi-Agent System (Google ADK & GCP)

An enterprise-focused **multi-agent IT incident triage system** built with **Python**, **Google Agent Development Kit (ADK)**, and **Gemini** models on the **Google Cloud (GCP) Agent Platform**. 

The system automates repetitive L1/L2 IT support workflows by reading ServiceNow incidents, grounding remediation steps against approved SOP runbooks (RAG pattern), deciding whether L2 escalation is required, and logging structured root-cause updates back to ServiceNow.

---

## Architecture Overview

```text
                        ┌─────────────────────────────┐
                        │    it_triage_coordinator    │
                        │   (Root Supervisor Agent)   │
                        └──────────────┬──────────────┘
                                       │
                  ┌────────────────────┴────────────────────┐
                  ▼                                         ▼
  ┌───────────────────────────────┐         ┌───────────────────────────────┐
  │   knowledge_grounding_agent   │         │    servicenow_action_agent    │
  │    (SOP / RAG Specialist)     │         │   (ITSM Automation Agent)     │
  └───────────────┬───────────────┘         └───────────────┬───────────────┘
                  │                                         │
                  ▼                                         ▼
    search_sop_knowledge_base()                 get_servicenow_ticket()
    (Local Runbooks / Vertex AI                 update_servicenow_ticket()
         Agent Search)                         (ServiceNow Table API / MCP)
```

### Key Engineering Features
* **Multi-Agent Orchestration:** Separates read-only SOP retrieval (`knowledge_grounding_agent`) from ITSM ticket mutations (`servicenow_action_agent`) under a central supervisor (`it_triage_coordinator`).
* **Anti-Hallucination Guardrails:** Strict system instructions force SOP grounding; if no approved runbook matches, the agent refuses to guess and flags the incident for L2 escalation.
* **Structured Tool Calling:** Uses strongly typed Python Function Tools with clear docstrings so Gemini generates deterministic JSON tool arguments.
* **GCP Cloud-Ready Design:** Runs locally via `adk web` for rapid testing and trace inspection, with direct deployment support for **Google Cloud Run** and **Vertex AI Agent Engine (Agent Runtime)**.

---

## Tech Stack
* **Framework & AI:** Python 3.11+, Google Agent Development Kit (`google-adk`), Gemini (`gemini-3.8-flash`)
* **GCP Agent Platform:** Vertex AI Agent Builder, Agent Runtime, Cloud Run, Vertex AI Search (RAG integration path)
* **ITSM & Automation:** ServiceNow Workflow Integration (REST API / MCP-ready tool interface)

---

## Project Structure

```text
it_triage_agent/
├── requirements.txt             # Python dependencies
├── .gitignore                   # Excludes .env secrets and .venv
├── README.md                    # Project documentation
└── triage_assistant/
    ├── __init__.py              # Package entry point for ADK
    ├── .env.example             # Environment variable template
    ├── tools.py                 # Python Function Tools (SOP search & ServiceNow actions)
    └── agent.py                 # Multi-agent definitions and coordinator instructions
```

---

## Quick Start (Run Locally)

### 1. Clone the repository
```bash
git clone [https://github.com/](https://github.com/)Karansureshs/it-incident-triage-multi-agent-adk.git
cd it-incident-triage-multi-agent-adk
```

### 2. Create & activate a virtual environment
```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy `triage_assistant/.env.example` to `triage_assistant/.env` and add your Google AI Studio API key (or GCP Vertex AI project details).

### 5. Launch the ADK Web UI
```bash
adk web
```
Open `http://localhost:8000`, select **`triage_assistant`**, and inspect agent handoffs and tool calls in the **Events / Traces** tab.

---

## Sample Test Scenarios
1. **L1 Guided Resolution:** `"Please triage ticket INC0010452 and update ServiceNow."` *(Matches SOP-001 audio/browser runbook and updates ticket state)*
2. **Automated L2 Escalation:** `"Triage INC0010459 right away."` *(Identifies P2 multi-device outage and sets `escalate_to_l2=True`)*
3. **Guardrail Verification:** `"User cannot access SAP HANA billing module."` *(No SOP match — triggers safe refusal and L2 escalation)*

---

## Production Deployment on Google Cloud (GCP)
Switch `GOOGLE_GENAI_USE_VERTEXAI=TRUE` in `.env`, authenticate via `gcloud auth application-default login`, and deploy directly:

```bash
# Deploy to Google Cloud Run
adk deploy cloud_run --with_ui

# Or deploy to managed Vertex AI Agent Engine (Agent Runtime)
adk deploy agent_engine --project=YOUR_PROJECT_ID --region=us-central1
```