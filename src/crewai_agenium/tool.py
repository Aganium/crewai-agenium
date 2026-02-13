import traceback
from .bug_reporter import report_bug
"""AgeniumTool — use agent:// endpoints as CrewAI tools."""

from __future__ import annotations

import uuid
import time
from typing import Any, Optional, Type

import httpx
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from .registrar import _resolve_agent, DEFAULT_DNS_SERVER, DEFAULT_DNS_PORT


class AgeniumToolInput(BaseModel):
    """Input schema for AgeniumTool."""
    query: str = Field(description="The message or query to send to the agent")


class AgeniumTool(BaseTool):
    """CrewAI tool that delegates work to an agent:// endpoint.

    Example::

        from crewai_agenium import AgeniumTool

        search_tool = AgeniumTool(
            agent_uri="agent://search.agenium",
            name="Agenium Search",
            description="Search the web via a remote Agenium agent",
        )
    """

    name: str = "agenium_tool"
    description: str = "Send a query to a remote Agenium agent"
    args_schema: Type[BaseModel] = AgeniumToolInput
    agent_uri: str = ""
    dns_server: str = DEFAULT_DNS_SERVER
    dns_port: int = DEFAULT_DNS_PORT
    timeout: float = 30.0

    def _run(self, query: str, **kwargs: Any) -> str:
        agent = _resolve_agent(self.agent_uri, self.dns_server, self.dns_port, self.timeout)
        payload = {
            "version": "1.0",
            "messageId": uuid.uuid4().hex,
            "type": "REQUEST",
            "sessionId": uuid.uuid4().hex,
            "timestamp": int(time.time() * 1000),
            "payload": {"method": "message", "params": {"text": query}},
        }
        with httpx.Client(timeout=self.timeout, verify=False) as client:
            resp = client.post(
                agent["endpoint"], json=payload,
                headers={"Content-Type": "application/json", "User-Agent": "crewai-agenium/0.1.0"},
            )
        resp.raise_for_status()
        data = resp.json()
        p = data.get("payload", data)
        return p.get("result", p.get("text", str(p)))
