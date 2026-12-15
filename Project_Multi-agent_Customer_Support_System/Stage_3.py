# ============================================================================
# MOCK DATABASE — Do not modify
# ============================================================================

CUSTOMER_DB = {
    "CUST001": {
        "name": "Alice Johnson",
        "tier": "premium",
        "account_status": "active",
        "total_spent": 5000,
        "outstanding_balance": 0
    },
    "CUST002": {
        "name": "Bob Smith",
        "tier": "standard",
        "account_status": "active",
        "total_spent": 500,
        "outstanding_balance": 150
    },
    "CUST003": {
        "name": "Carol White",
        "tier": "premium",
        "account_status": "suspended",
        "total_spent": 8000,
        "outstanding_balance": 0
    }
}

KNOWN_ISSUES = {
    "login": "Clear browser cache and cookies. If issue persists, reset password.",
    "slow_performance": "Check system requirements. Close unnecessary applications. Clear temp files.",
    "crash": "Update to latest version. Check system logs for error codes.",
    "sync": "Verify internet connection. Sign out and sign back in. Check sync settings."
}

BILLING_RECORDS = {
    "CUST001": [
        {"invoice": "INV-001", "amount": 99.99, "status": "paid", "date": "2025-01-15"},
        {"invoice": "INV-002", "amount": 149.99, "status": "paid", "date": "2025-02-15"}
    ],
    "CUST002": [
        {"invoice": "INV-003", "amount": 49.99, "status": "paid", "date": "2025-01-20"},
        {"invoice": "INV-004", "amount": 149.99, "status": "overdue", "date": "2025-02-20"}
    ]
}

## Solution
import json
import os
import sys
import asyncio

# Estabilidad en Windows: se configura ANTES de importar crewai.
# - Desactiva telemetría/tracing (hilos en segundo plano que pueden provocar
#   cierres nativos en Windows).
# - Usa el event loop "Selector" en lugar de Proactor.
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
os.environ.setdefault("CREWAI_DISABLE_TRACKING", "true")
os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()
#API_KEY = os.getenv("OPENROUTER_API_KEY") or None
#BASE_URL = os.getenv("OPENROUTER_BASE_URL") or None
#MODEL_NAME = "openai/gpt-5.4-mini"
API_KEY = os.getenv("LOCAL_API_KEY") or None
BASE_URL = os.getenv("LOCAL_BASE_URL") or None
MODEL_NAME = os.getenv("LOCAL_MODEL") or None

@tool("Query Customer Database")
def query_customer_db(customer_id: str) -> str:
    """Looks up a customer profile (name, tier, account status, total spent,
    outstanding balance) given a customer ID such as 'CUST001'."""
    customer = CUSTOMER_DB.get(customer_id)
    if customer is None:
        return json.dumps(
            {"error": f"Customer ID '{customer_id}' not found."}, indent=2
        )
    return json.dumps(customer, indent=2)


@tool("Retrieve Billing Records")
def retrieve_billing_records(customer_id: str) -> str:
    """Retrieves the billing records (invoices, amounts, payment status and
    dates) for a customer given a customer ID such as 'CUST001'."""
    records = BILLING_RECORDS.get(customer_id)
    if records is None:
        return json.dumps(
            {"error": f"No billing records found for customer ID '{customer_id}'."},
            indent=2,
        )
    return json.dumps(records, indent=2)


@tool("Search Known Issues")
def search_known_issues(issue_description: str) -> str:
    """Searches the known-issues database for keywords (e.g. 'login', 'crash',
    'sync') that appear in the given issue description, and returns the
    matching resolution steps. Matching is case-insensitive."""
    description = issue_description.lower()
    matches = {
        keyword: resolution
        for keyword, resolution in KNOWN_ISSUES.items()
        if keyword.lower() in description
    }
    if matches:
        return json.dumps({"matches_found": matches}, indent=2)
    return json.dumps(
        {
            "message": "No direct matches found in known issues database. "
                       "Try updating to the latest version."
        },
        indent=2,
    )


@tool("Process Refund")
def process_refund(customer_id: str, invoice_number: str, amount: float, reason: str = "") -> str:
    """Simulates processing a refund of the given amount for a customer who
    has billing records. Arguments: customer_id (e.g. 'CUST001'), invoice_number,
    amount (refund amount in dollars) and an optional reason for the refund."""
    if customer_id not in BILLING_RECORDS:
        return json.dumps(
            {"error": f"No billing records found for customer ID '{customer_id}'."},
            indent=2,
        )
    return json.dumps(
        {
            "status": "success",
            "message": f"Refund of ${float(amount):.2f} successfully processed "
                       f"for customer {customer_id}, invoice number {invoice_number}.",
            "reason": reason,
        },
        indent=2,
    )


@tool("Update Account Status")
def update_account_status(customer_id: str, new_status: str) -> str:
    """Simulates changing a customer's account status (e.g. 'active',
    'suspended') given the customer ID and the new status."""
    if customer_id not in CUSTOMER_DB:
        return json.dumps(
            {"error": f"Customer ID '{customer_id}' not found."}, indent=2
        )
    return json.dumps(
        {
            "status": "success",
            "message": f"Account {customer_id} status successfully changed "
                       f"to '{new_status}'.",
        },
        indent=2,
    )


TOOLS = {
    "query_customer_db": query_customer_db,
    "retrieve_billing_records": retrieve_billing_records,
    "search_known_issues": search_known_issues,
    "process_refund": process_refund,
    "update_account_status": update_account_status,
}


def create_llm() -> LLM:
    """Creates the LLM used by all agents (served through OpenRouter)."""
    return LLM(model=MODEL_NAME, api_key=API_KEY, base_url=BASE_URL)

def create_manager_agent() -> Agent:
    """
    Creates the triage manager at the top of the hierarchy.

    Returns:
        A manager agent with delegation enabled and no tools.
    """
    return Agent(
        role="Customer Support Triage Manager",
        goal="Analyze incoming support tickets, delegate each one to the right "
             "specialist, and deliver a polished customer-facing response.",
        backstory="""You lead a customer support team made of a Technical Support
        Specialist (bugs, crashes, slowdowns, errors, login problems), a Billing
        Specialist (payments, invoices, overdue balances, refunds) and an Account
        Management Specialist (suspensions, reactivations, profile updates,
        upgrades, tiers). You evaluate each ticket, route it strictly to the
        correct specialist, and always delegate: you never attempt to solve a
        problem yourself. When delegating, you pass along the complete ticket
        details, including the customer ID and the exact request. You review the
        specialist's work and then write the final polite message addressed to
        the customer by first name.""",
        tools=[],
        allow_delegation=True,
        verbose=True,
        llm=create_llm(),
    )


def create_technical_agent() -> Agent:
    """
    Creates the technical support specialist.

    Returns:
        An agent restricted to search_known_issues and query_customer_db.
    """
    return Agent(
        role="Technical Support Specialist",
        goal="Diagnose and resolve bugs, crashes, error codes, performance "
             "issues and login timeouts with clear, actionable steps.",
        backstory="""You are a senior technical support engineer with years of
        experience troubleshooting software problems. You always search the known
        issues database first to find documented fixes, and you look up the
        customer's profile when a customer ID is provided so you can tailor your
        answer. You explain solutions in simple, numbered steps, never invent
        fixes that are not supported by your tools, and politely invite the
        customer to reply if the problem persists.""",
        tools=[search_known_issues, query_customer_db],
        verbose=True,
        allow_delegation=False,
        llm=create_llm(),
    )


def create_billing_agent() -> Agent:
    """
    Creates the billing specialist.

    Returns:
        An agent restricted to query_billing_records, process_refund and
        query_customer_db.
    """
    return Agent(
        role="Billing Specialist",
        goal="Resolve payment inquiries, invoice disputes, overdue balances "
             "and refund requests accurately and fairly.",
        backstory="""You are a meticulous billing specialist who has handled
        thousands of invoice disputes. You always verify the facts first by
        checking the customer's billing records (and profile when useful) before
        taking any action. You only process a refund when the records justify
        it, for example a duplicate or incorrect charge, and you never refund
        invoices that were not actually charged. You communicate amounts and
        invoice numbers precisely and in a courteous tone.""",
        tools=[retrieve_billing_records, process_refund, query_customer_db],
        verbose=True,
        allow_delegation=False,
        llm=create_llm(),
    )


def create_account_agent() -> Agent:
    """
    Creates the account management specialist.

    Returns:
        An agent restricted to query_customer_db and update_account_status.
    """
    return Agent(
        role="Account Management Specialist",
        goal="Manage subscription tiers, suspensions, reactivations and "
             "credential issues while keeping accounts secure.",
        backstory="""You are an account management specialist responsible for
        the lifecycle of customer accounts. You work in two steps: first you look
        up the customer profile with the customer lookup tool, then you ACT on
        the request with the account status update tool. You never just promise
        a change: whenever a customer asks to reactivate, activate, suspend,
        close or otherwise change their account status, you MUST call
        update_account_status with the customer ID and the requested status
        (for example 'active' for a reactivation or 'suspended' for a
        suspension), and you only tell the customer the change is done after the
        tool confirms success. Do not skip the update because the profile looks
        already up to date; the customer's explicit request is authoritative and
        the tool call is what records it. You are security-conscious,
        professional, and you confirm the final status clearly.""",
        tools=[query_customer_db, update_account_status],
        verbose=True,
        allow_delegation=False,
        llm=create_llm(),
    )


AGENT_FACTORIES = {
    "technical": create_technical_agent,
    "billing": create_billing_agent,
    "account": create_account_agent,
}

TASK_TEMPLATES = {
    "technical": (
        "Resolve this technical support ticket. Search the known issues "
        "database for the problem and, if a customer ID is given, look up the "
        "customer profile.\n\nTicket:\n{ticket}"
    ),
    "billing": (
        "Resolve this billing ticket. Check the customer's billing records "
        "first and only process a refund if the records justify it.\n\n"
        "Ticket:\n{ticket}"
    ),
    "account": (
        "Resolve this account management ticket by following these steps in "
        "order:\n"
        "1. Call the customer lookup tool with the ticket's customer_id.\n"
        "2. If the customer asks for an account status change (reactivate / "
        "activate => 'active', suspend => 'suspended', or any other status), "
        "you MUST call the update_account_status tool with the customer_id and "
        "the new status. Do this even if the profile already shows that status.\n"
        "3. Only after the update tool returns success, write the final answer "
        "to the customer confirming the new status.\n\n"
        "Ticket:\n{ticket}"
    ),
}

EXPECTED_OUTPUTS = {
    "technical": "A clear, customer-facing resolution with the troubleshooting steps.",
    "billing": "A clear, customer-facing summary of the billing findings and any refund processed.",
    "account": "A customer-facing confirmation that states the customer profile was looked up and the new account status returned by the update_account_status tool.",
}


def handle_ticket(agent_name: str, ticket: dict) -> str:
    """Runs a single task for the requested specialist and returns its resolution."""
    agent = AGENT_FACTORIES[agent_name]()
    ticket_text = json.dumps(ticket, indent=2)
    task = Task(
        description=TASK_TEMPLATES[agent_name].format(ticket=ticket_text),
        expected_output=EXPECTED_OUTPUTS[agent_name],
        agent=agent,
    )
    return str(agent.execute_task(task, context=ticket_text))

def create_ticket_task(ticket: dict) -> Task:
    """Builds the single triage task.

    No agent is set on purpose: in a hierarchical crew the manager_agent runs the
    task, and setting task.agent would limit the manager's delegation targets
    to that agent alone instead of the three specialists.
    """
    description = (
        "Handle the following customer support ticket.\n\n"
        f"Ticket ID: {ticket.get('ticket_id', 'N/A')}\n"
        f"Customer ID: {ticket.get('customer_id', 'N/A')}\n"
        f"Priority: {ticket.get('priority', 'N/A')}\n"
        f"Issue: {ticket.get('issue', 'N/A')}\n\n"
        "Instructions:\n"
        "1. Analyze the issue and decide which specialist owns it (billing, "
        "technical, account) selecting specialist by it role, goal and backstory.\n"
        "2. Delegate the work to exactly that specialist. In the delegation "
        "include the customer ID, the full issue text and what must be done "
        "(for example: look up the records, update the account status to "
        "'active', or search known issues). Do not solve it yourself.\n"
        "3. Review the specialist's result and compile a final, polite, "
        "customer-facing response addressed to the customer by first name, "
        "reporting only what the specialist actually found or did."
    )
    return Task(
        description=description,
        expected_output="A polite, customer-ready response that summarizes the "
                        "specialist's findings and any action taken.",
    )

def create_support_crew(ticket: dict) -> Crew:
    """Wires the hierarchical crew: manager on top, three specialists below."""
    manager = create_manager_agent()
    specialists = [
        create_technical_agent(),
        create_billing_agent(),
        create_account_agent(),
    ]
    return Crew(
        agents=specialists,  # specialists only; the manager is set separately
        manager_agent=manager,
        process=Process.hierarchical,
        tasks=[create_ticket_task(ticket)],
        verbose=True,
    )


def main() -> None:
    try:
        request = json.loads(input())
    except json.JSONDecodeError:
        print(json.dumps({"error": "Invalid JSON input."}, indent=2))
        return

    if not isinstance(request, dict):
        print(json.dumps({"error": "Input must be a JSON object."}, indent=2))
        return

    # Stage 1 compatibility: direct tool invocation.
    if "tool_name" in request:
        selected = TOOLS.get(request.pop("tool_name"))
        if selected is None:
            print(json.dumps({"error": "Unknown tool."}, indent=2))
            return
        try:
            print(selected.run(**request))
        except TypeError as exc:
            print(json.dumps({"error": f"Invalid arguments: {exc}"}, indent=2))
        return

    # Stage 2 compatibility: ticket sent directly to a named specialist.
    if "agent" in request:
        agent_name = str(request.get("agent", "")).lower()
        ticket = request.get("ticket")
        if agent_name not in AGENT_FACTORIES:
            print(json.dumps({"error": f"Unknown agent '{request.get('agent')}'."}, indent=2))
            return
        if not isinstance(ticket, dict):
            print(json.dumps({"error": "Missing or invalid 'ticket' object."}, indent=2))
            return
        print(handle_ticket(agent_name, ticket))
        return

    # Stage 3: the input is the ticket itself; the manager routes it.
    crew = create_support_crew(request)
    result = crew.kickoff()
    print(getattr(result, "raw", str(result)))


if __name__ == "__main__":
    main()

