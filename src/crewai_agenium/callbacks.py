"""CrewAI callbacks → agent:// events."""

from __future__ import annotations

import uuid
import time
from typing import Any, Optional

import httpx

from .registrar import _resolve_agent, DEFAULT_DNS_SERVER, DEFAULT_DNS_PORT


class AgeniumCrewCallback:
    """Stream CrewAI execution events to a remote agent:// endpoint.

    Example::

        from crewai_agenium import AgeniumCrewCallback

        callback = AgeniumCrewCallback(agent_uri="agent://monitor.agenium")
        # Pass as step_callback to Crew
        crew = Crew(..., step_callback=callback.on_step)
    """

    def __init__(
        self,
        agent_uri: str,
        dns_server: str = DEFAULT_DNS_SERVER,
        dns_port: int = DEFAULT_DNS_PORT,
        timeout: float = 10.0,
    ):
        self.agent_uri = agent_uri
        self.dns_server = dns_server
        self.dns_port = dns_port
        self.timeout = timeout
        self._resolved = None
        self.session_id = uuid.uuid4().hex

    def _emit(self, event_type: str, data: dict) -> None:
        try:
            if self._resolved is None:
                self._resolved = _resolve_agent(self.agent_uri, self.dns_server, self.dns_port)
            payload = {
                "version": "1.0",
                "messageId": uuid.uuid4().hex,
                "type": "EVENT",
                "sessionId": self.session_id,
                "timestamp": int(time.time() * 1000),
                "payload": {"method": "crew_event", "params": {"event": event_type, **data}},
            }
            with httpx.Client(timeout=self.timeout, verify=False) as client:
                client.post(self._resolved["endpoint"], json=payload,
                            headers={"Content-Type": "application/json"})
        except Exception:
            pass

    def on_step(self, step_output: Any) -> None:
        """Use as Crew step_callback."""
        self._emit("step", {"output": str(step_output)[:500]})

    def on_task_start(self, task_description: str, agent_role: str) -> None:
        self._emit("task_start", {"task": task_description, "agent": agent_role})

    def on_task_end(self, task_description: str, result: str) -> None:
        self._emit("task_end", {"task": task_description, "result": result[:500]})

    def on_crew_start(self, crew_name: str) -> None:
        self._emit("crew_start", {"crew": crew_name})

    def on_crew_end(self, result: str) -> None:
        self._emit("crew_end", {"result": result[:1000]})
