import datetime
from typing import Any

# Simulated enterprise SOP Knowledge Base (swap for VertexAiSearchTool in GCP)
SOP_KNOWLEDGE_BASE = [
    {
        "sop_id": "SOP-001",
        "category": "Audio / Browser Compliance",
        "keywords": ["audio", "microphone", "mic", "browser", "call drop", "webrtc"],
        "steps": [
            "1. Verify browser is Chrome/Edge on the latest approved enterprise version.",
            "2. Check site permissions: allow Microphone and Sound for the SaaS portal.",
            "3. Clear cached site data and disable conflicting browser extensions.",
            "4. Run WebRTC network check; if packet loss > 2%, escalate to L2 Network.",
        ],
    },
    {
        "sop_id": "SOP-002",
        "category": "Access / RBAC / Login Failure",
        "keywords": ["login", "access", "permission", "supervisor", "locked", "mfa", "sso"],
        "steps": [
            "1. Confirm user account is active and not locked in Identity Provider.",
            "2. Verify assigned RBAC role (Agent vs. Supervisor) matches approved RITM.",
            "3. Trigger MFA reset if user changed devices.",
            "4. If SAML assertion fails across multiple users, escalate immediately to L2 IAM.",
        ],
    },
    {
        "sop_id": "SOP-003",
        "category": "Device Offline / Firmware",
        "keywords": ["offline", "device", "phone", "firmware", "disconnected"],
        "steps": [
            "1. Pull last-seen timestamp and diagnostic logs from Admin Portal / OpsRamp.",
            "2. Check if an approved firmware Change Request is currently in progress.",
            "3. If single device is offline > 15 mins, notify Onsite Network Team with logs.",
            "4. If multiple devices in same region are offline, trigger P2 outage escalation.",
        ],
    },
]

# Simulated ServiceNow Incident Store
MOCK_TICKETS: dict[str, dict[str, Any]] = {
    "INC0010452": {
        "ticket_id": "INC0010452",
        "caller": "priya.sharma@enterprise.com",
        "short_description": "Agent microphone not working during customer calls on Chrome",
        "priority": "P3",
        "state": "New",
        "work_notes": [],
    },
    "INC0010459": {
        "ticket_id": "INC0010459",
        "caller": "rohit.verma@enterprise.com",
        "short_description": "Multiple desk devices showing offline in Chennai floor 3 after morning check",
        "priority": "P2",
        "state": "New",
        "work_notes": [],
    },
}


def search_sop_knowledge_base(issue_query: str) -> dict:
    """Searches internal IT troubleshooting SOPs and runbooks for matching remediation steps.

    Args:
        issue_query: Short description or keywords describing the IT incident.

    Returns:
        A dictionary containing matched SOP documents or a not-found status.
    """
    query_lower = issue_query.lower()
    matches = [
        sop for sop in SOP_KNOWLEDGE_BASE
        if any(kw in query_lower for kw in sop["keywords"])
    ]
    if not matches:
        return {
            "status": "not_found",
            "message": "No matching SOP found. Escalate to L2 engineering.",
        }
    return {"status": "success", "matched_sops": matches}


def get_servicenow_ticket(ticket_id: str) -> dict:
    """Fetches incident details from ServiceNow by ticket ID.

    Args:
        ticket_id: The ServiceNow incident number (e.g., 'INC0010452').

    Returns:
        A dictionary with ticket status and incident metadata.
    """
    ticket = MOCK_TICKETS.get(ticket_id.strip().upper())
    if not ticket:
        return {
            "status": "error",
            "error_message": f"Ticket '{ticket_id}' not found in ServiceNow.",
        }
    return {"status": "success", "ticket": ticket}


def update_servicenow_ticket(
    ticket_id: str,
    root_cause_summary: str,
    recommended_steps: str,
    escalate_to_l2: bool,
) -> dict:
    """Updates a ServiceNow incident with structured triage notes and escalation status.

    Args:
        ticket_id: The ServiceNow incident number (e.g., 'INC0010452').
        root_cause_summary: Concise summary of the probable root cause.
        recommended_steps: Grounded remediation steps from approved SOPs.
        escalate_to_l2: True if the incident requires L2 engineering escalation.

    Returns:
        A dictionary confirming the updated ServiceNow ticket state.
    """
    key = ticket_id.strip().upper()
    ticket = MOCK_TICKETS.get(key)
    if not ticket:
        return {"status": "error", "error_message": f"Ticket '{ticket_id}' not found."}

    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    note = {
        "timestamp": timestamp,
        "root_cause_summary": root_cause_summary,
        "recommended_steps": recommended_steps,
        "escalate_to_l2": escalate_to_l2,
    }
    ticket["work_notes"].append(note)
    ticket["state"] = "Escalated to L2" if escalate_to_l2 else "In Progress - L1 Guided"

    return {
        "status": "success",
        "ticket_id": key,
        "new_state": ticket["state"],
        "logged_note": note,
    }