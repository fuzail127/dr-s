"""The MCP layer: tools are registered, call through to the engine, and pass validation
errors back to the model with their reason."""
import asyncio

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from drs import mcp_server


@pytest.fixture(autouse=True)
def _isolated_store(store, monkeypatch):
    monkeypatch.setattr(mcp_server, "_store", store)


def test_expected_tools_registered():
    names = {t.name for t in asyncio.run(mcp_server.mcp.list_tools())}
    assert names == {"list_patients", "list_medications", "screen_red_flags", "get_relevant_labs",
                     "reconcile_medications", "submit_request", "list_inbox", "get_packet", "record_decision",
                     "close_item"}


def test_physician_flow_through_tools():
    out = mcp_server.submit_request("P002", "M1", "ran_out", message="need a refill")
    assert out["recommendation"] == "refill_and_order_labs"
    assert [p["id"] for p in mcp_server.list_inbox()["packets"]] == [out["packet_id"]]
    assert "PACKET" in mcp_server.get_packet(out["packet_id"])["text"]
    assert mcp_server.record_decision(out["packet_id"], "approve", "Dr T")["reply_key"] == "refill_sent_labs"


def test_validation_errors_reach_the_model_with_a_reason():
    out = mcp_server.submit_request("P002", "M1", "ran_out")
    with pytest.raises(ToolError, match="needs a note"):
        mcp_server.record_decision(out["packet_id"], "reject", "Dr T")
    with pytest.raises(ToolError, match="Unknown patient"):
        mcp_server.list_medications("P999")


def test_list_patients_filters_and_caps():
    assert [p["patient_id"] for p in mcp_server.list_patients(query="huda")] == ["P005"]
    assert len(mcp_server.list_patients(limit=2)) == 2
