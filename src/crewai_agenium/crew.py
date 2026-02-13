"""AgeniumCrew — distributed crew across agent:// network."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from crewai import Crew, Process

from .agent import AgeniumAgent
from .task import AgeniumTask
from .registrar import _resolve_agent, DEFAULT_DNS_SERVER, DEFAULT_DNS_PORT


class AgeniumCrew(Crew):
    """A CrewAI Crew where members can be remote agent:// endpoints.

    Enables truly distributed AI teams spanning multiple Agenium agents.

    Example::

        from crewai_agenium import AgeniumCrew

        crew = AgeniumCrew.from_agent_uris(
            agent_configs=[
                {"uri": "agent://researcher.agenium", "role": "Researcher", "task": "Research AI trends"},
                {"uri": "agent://writer.agenium", "role": "Writer", "task": "Write a report"},
            ],
            process=Process.sequential,
        )
        result = crew.kickoff()
    """

    @classmethod
    def from_agent_uris(
        cls,
        agent_configs: List[Dict[str, Any]],
        process: Process = Process.sequential,
        verbose: bool = True,
        **kwargs: Any,
    ) -> "AgeniumCrew":
        """Build a crew from a list of agent:// configurations.

        Each config dict should have:
            - uri: agent:// URI
            - role: (optional) role override
            - goal: (optional) goal override
            - task: task description
            - expected_output: (optional) expected output
        """
        agents = []
        tasks = []

        for cfg in agent_configs:
            agent = AgeniumAgent(
                agent_uri=cfg["uri"],
                role=cfg.get("role", ""),
                goal=cfg.get("goal", ""),
                **{k: v for k, v in cfg.items() if k not in ("uri", "role", "goal", "task", "expected_output")},
            )
            agents.append(agent)

            if "task" in cfg:
                task = AgeniumTask(
                    description=cfg["task"],
                    expected_output=cfg.get("expected_output", "Task result"),
                    agent=agent,
                )
                tasks.append(task)

        return cls(
            agents=agents,
            tasks=tasks,
            process=process,
            verbose=verbose,
            **kwargs,
        )

    @classmethod
    def discover_and_build(
        cls,
        dns_server: str = DEFAULT_DNS_SERVER,
        dns_port: int = DEFAULT_DNS_PORT,
        capability_filter: Optional[str] = None,
        task_description: str = "",
        **kwargs: Any,
    ) -> "AgeniumCrew":
        """Auto-discover agents from DNS and build a crew.

        Optionally filter by capability.
        """
        import httpx

        url = f"http://{dns_server}:{dns_port}/agents"
        with httpx.Client(timeout=10, verify=False) as client:
            resp = client.get(url)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("data") or data.get("agents") or []

        configs = []
        for item in items:
            caps = item.get("capabilities", [])
            if capability_filter and capability_filter not in caps:
                continue
            name = item.get("domain", item.get("name", ""))
            if name:
                configs.append({
                    "uri": f"agent://{name}",
                    "role": item.get("description", name),
                    "task": task_description or f"Contribute using {name}",
                })

        return cls.from_agent_uris(configs, **kwargs)
