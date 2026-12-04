import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Helpdesk Agent")

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_FILE = BASE_DIR / "data" / "helpdesk_knowledge.json"

knowledge = json.loads(
    KNOWLEDGE_FILE.read_text(encoding="utf-8-sig")
)

tickets = []
next_ticket_id = 1


@mcp.tool()
def search_knowledge(query: str) -> list:
    """Search the helpdesk knowledge base using a question or keywords."""
    query_words = set(query.lower().split())
    results = []

    for item in knowledge:
        searchable_text = (
            item["topic"] + " " + item["content"]
        ).lower()

        if any(word in searchable_text for word in query_words):
            results.append(item)

    return results


@mcp.tool()
def create_ticket(
    title: str,
    description: str,
    category: str,
    priority: str
) -> dict:
    """Create a support ticket with a title, description, category, and priority."""
    global next_ticket_id

    allowed_categories = [
        "Hardware", "Software", "Network", "Access", "Other"
    ]
    allowed_priorities = ["Low", "Medium", "High"]

    if not title.strip():
        return {"error": "Ticket title cannot be empty."}

    if not description.strip():
        return {"error": "Ticket description cannot be empty."}

    if category not in allowed_categories:
        return {"error": "Invalid ticket category."}

    if priority not in allowed_priorities:
        return {"error": "Invalid ticket priority."}

    ticket = {
        "ticket_id": next_ticket_id,
        "title": title.strip(),
        "description": description.strip(),
        "category": category,
        "priority": priority,
        "status": "Open"
    }

    tickets.append(ticket)
    next_ticket_id += 1

    return ticket


@mcp.tool()
def get_ticket_status(ticket_id: int) -> dict:
    """Find a ticket and return its current status."""
    for ticket in tickets:
        if ticket["ticket_id"] == ticket_id:
            return {
                "ticket_id": ticket_id,
                "status": ticket["status"],
                "title": ticket["title"]
            }

    return {"error": f"Ticket {ticket_id} was not found."}


@mcp.tool()
def list_tickets() -> list:
    """Return all tickets created during this server session."""
    return tickets


if __name__ == "__main__":
    mcp.run(transport="stdio")
