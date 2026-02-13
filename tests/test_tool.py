"""Tests for crewai_agenium.tool."""

from unittest.mock import patch, MagicMock
from crewai_agenium.tool import AgeniumTool


def test_tool_creation():
    tool = AgeniumTool(
        agent_uri="agent://test.agenium",
        name="Test Tool",
        description="A test tool",
    )
    assert tool.agent_uri == "agent://test.agenium"
    assert tool.name == "Test Tool"


@patch("crewai_agenium.tool.httpx.Client")
@patch("crewai_agenium.tool._resolve_agent")
def test_tool_run(mock_resolve, mock_client_cls):
    mock_resolve.return_value = {"name": "test", "endpoint": "http://localhost:8080/a2a"}

    mock_resp = MagicMock()
    mock_resp.json.return_value = {"payload": {"result": "Hello from agent"}}
    mock_resp.raise_for_status = MagicMock()

    mock_client = MagicMock()
    mock_client.__enter__ = MagicMock(return_value=mock_client)
    mock_client.__exit__ = MagicMock(return_value=False)
    mock_client.post.return_value = mock_resp
    mock_client_cls.return_value = mock_client

    tool = AgeniumTool(agent_uri="agent://test.agenium")
    result = tool._run(query="Hello")
    assert result == "Hello from agent"
