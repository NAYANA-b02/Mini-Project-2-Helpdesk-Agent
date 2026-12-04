import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

import mcp_server


def setup_function():
    mcp_server.tickets.clear()
    mcp_server.next_ticket_id = 1


def test_search_knowledge():
    results = mcp_server.search_knowledge("ticket priority")
    assert len(results) > 0


def test_create_ticket():
    result = mcp_server.create_ticket(
        "Laptop issue",
        "Laptop is not starting",
        "Hardware",
        "High"
    )

    assert result["ticket_id"] == 1
    assert result["status"] == "Open"


def test_reject_empty_title():
    result = mcp_server.create_ticket(
        "",
        "Laptop is not starting",
        "Hardware",
        "High"
    )

    assert "error" in result


def test_reject_invalid_priority():
    result = mcp_server.create_ticket(
        "Laptop issue",
        "Laptop is not starting",
        "Hardware",
        "Urgent"
    )

    assert "error" in result


def test_get_ticket_status():
    mcp_server.create_ticket(
        "VPN issue",
        "Cannot connect to VPN",
        "Network",
        "Medium"
    )

    result = mcp_server.get_ticket_status(1)

    assert result["ticket_id"] == 1
    assert result["status"] == "Open"


def test_ticket_not_found():
    result = mcp_server.get_ticket_status(999)
    assert "error" in result
