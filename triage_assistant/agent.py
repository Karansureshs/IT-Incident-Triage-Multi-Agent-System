from google.adk.agents import Agent
from .tools import (
    search_sop_knowledge_base,
    get_servicenow_ticket,
    update_servicenow_ticket,
)

MODEL_ID = "gemini-3.5-flash-lite"

# Sub-Agent 1: RAG / Knowledge Grounding Specialist
# Note: On GCP, replace tools=[search_sop_knowledge_base] with
# VertexAiSearchTool(data_store_id="projects/.../dataStores/...")
knowledge_agent = Agent(
    name="knowledge_grounding_agent",
    model=MODEL_ID,
    description="Searches enterprise SOPs and troubleshooting runbooks to find verified resolution steps.",
    instruction=(
        "You are an IT Knowledge Grounding Specialist. "
        "Always call `search_sop_knowledge_base` before answering. "
        "Return ONLY steps grounded in the retrieved SOPs. "
        "If no SOP matches, explicitly state that no verified runbook exists and recommend L2 escalation. "
        "Never invent troubleshooting steps."
    ),
    tools=[search_sop_knowledge_base],
)

# Sub-Agent 2: ServiceNow Ticket Action Specialist
ticket_action_agent = Agent(
    name="servicenow_action_agent",
    model=MODEL_ID,
    description="Reads ServiceNow incident tickets and writes structured triage notes or L2 escalations.",
    instruction=(
        "You are a ServiceNow Automation Specialist. "
        "Use `get_servicenow_ticket` to fetch incident details and `update_servicenow_ticket` "
        "to post clear, concise root-cause summaries and grounded steps. "
        "Always confirm the updated ticket state back to the coordinator."
    ),
    tools=[get_servicenow_ticket, update_servicenow_ticket],
)

# Root Coordinator Agent: Multi-Agent Orchestrator
root_agent = Agent(
    name="it_triage_coordinator",
    model=MODEL_ID,
    description="Supervisor agent that orchestrates IT incident triage across SOP lookup and ServiceNow updates.",
    instruction=(
        "You are the Lead IT Incident Triage Coordinator.\n"
        "Follow this exact workflow when given a ServiceNow ticket ID or incident description:\n"
        "1. If a ticket ID is provided, delegate to `servicenow_action_agent` to fetch the ticket details.\n"
        "2. Delegate to `knowledge_grounding_agent` to retrieve verified SOP steps for the issue.\n"
        "3. Decide whether L1 can resolve it or if it must be escalated to L2 (escalate if P2/multi-user outage or no SOP exists).\n"
        "4. Delegate back to `servicenow_action_agent` to update the ticket with the root-cause summary, steps, and escalation flag.\n"
        "5. Present a clean final summary to the engineer containing: Ticket ID, Classification, Root Cause, Grounded SOP Steps, and Final Ticket Status."
    ),
    sub_agents=[knowledge_agent, ticket_action_agent],
)