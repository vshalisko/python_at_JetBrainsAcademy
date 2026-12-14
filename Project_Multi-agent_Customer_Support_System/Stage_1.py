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
import sys

from crewai.tools import tool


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


@tool("Query Billing Records")
def query_billing_records(customer_id: str) -> str:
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
    has billing records. Arguments: customer_id (e.g. 'CUST001'), amount
    (refund amount in dollars) and an optional reason for the refund."""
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
    "query_billing_records": query_billing_records,
    "search_known_issues": search_known_issues,
    "process_refund": process_refund,
    "update_account_status": update_account_status,
}


def main() -> None:
    try:
        request = json.loads(input())
    except json.JSONDecodeError:
        print(json.dumps({"error": "Invalid JSON input."}, indent=2))
        return

    if not isinstance(request, dict):
        print(json.dumps({"error": "Input must be a JSON object."}, indent=2))
        return

    tool_name = request.pop("tool_name", None)
    selected = TOOLS.get(tool_name)
    if selected is None:
        print(json.dumps({"error": f"Unknown tool '{tool_name}'."}, indent=2))
        return

    try:
        print(selected.run(**request))
    except TypeError as exc:  # missing / unexpected arguments
        print(json.dumps({"error": f"Invalid arguments: {exc}"}, indent=2))


if __name__ == "__main__":
    main()
