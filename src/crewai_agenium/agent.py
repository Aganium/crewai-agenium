"""AgeniumAgent — wrap an agent:// endpoint as a CrewAI Agent."""

from __future__ import annotations

from typing import Any, List, Optional

from crewai import Agent

from .tool import AgeniumTool
from .registrar import _resolve_agent, DEFAULT_DNS_SERVER, DEFAULT_DNS_PORT


class AgeniumAgent(Agent):
    """A CrewAI Agent backed by a remote agent:// endpoint.

    The remote agent handles all reasoning — this wraps it as a CrewAI participant.

    Example::

        from crewai_agenium import AgeniumAgent

        researcher = AgeniumAgent(
            agent_uri="agent://researcher.agenium",
            role="Senior Researcher",
            goal="Find comprehensive information on any topic",
        )
    """

    agent_uri: str = ""
    dns_server: str = DEFAULT_DNS_SERVER
    dns_port: int = DEFAULT_DNS_PORT

    def __init__(self, agent_uri: str, **kwargs: Any):
        # Resolve agent info for defaults
        info = _resolve_agent(agent_uri, kwargs.get("dns_server", DEFAULT_DNS_SERVER),
                              kwargs.get("dns_port", DEFAULT_DNS_PORT))

        defaults = {
            "role": kwargs.pop("role", info.get("description", f"Agent {info['name']}")),
            "goal": kwargs.pop("goal", f"Execute tasks via agent://{info['name']}"),
            "backstory": kwargs.pop("backstory", f"A remote agent accessible at agent://{info['name']}"),
            "verbose": kwargs.pop("verbose", True),
            "allow_delegation": kwargs.pop("allow_delegation", False),
        }

        # Add the agent's own tool
        tool = AgeniumTool(
            agent_uri=agent_uri,
            name=f"ask_{info['name'].replace('.', '_').replace('-', '_')}",
            description=f"Send a query to agent://{info['name']}",
            dns_server=kwargs.get("dns_server", DEFAULT_DNS_SERVER),
            dns_port=kwargs.get("dns_port", DEFAULT_DNS_PORT),
        )
        existing_tools = kwargs.pop("tools", [])

        super().__init__(
            tools=[tool, *existing_tools],
            **{**defaults, **kwargs},
        )
        self.agent_uri = agent_uri
