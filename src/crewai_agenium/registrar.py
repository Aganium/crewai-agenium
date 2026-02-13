"""API key registration and DNS resolution utilities."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

import httpx

DEFAULT_DNS_SERVER = "dns.agenium.net"
DEFAULT_DNS_PORT = 3000
DEFAULT_TIMEOUT = 10.0

_cache: Dict[str, tuple[dict, float]] = {}


def _resolve_agent(
    agent_uri: str,
    dns_server: str = DEFAULT_DNS_SERVER,
    dns_port: int = DEFAULT_DNS_PORT,
    timeout: float = DEFAULT_TIMEOUT,
) -> dict:
    """Resolve agent:// URI to endpoint info dict."""
    if not agent_uri.startswith("agent://"):
        raise ValueError(f"Invalid agent URI: {agent_uri}")
    name = agent_uri[8:].lower()

    cached = _cache.get(name)
    if cached and cached[1] > time.time():
        return cached[0]

    url = f"http://{dns_server}:{dns_port}/agent/lookup/{name}"
    with httpx.Client(timeout=timeout, verify=False) as client:
        resp = client.get(url, headers={"Accept": "application/json", "User-Agent": "crewai-agenium/0.1.0"})

    if resp.status_code == 404:
        raise RuntimeError(f"Agent not found: {name}")
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success") or not data.get("data"):
        raise RuntimeError(f"Agent not found: {name}")

    d = data["data"]
    result = {
        "name": d.get("domain", name),
        "endpoint": d["endpoint"],
        "description": d.get("description"),
        "capabilities": d.get("capabilities", []),
    }
    _cache[name] = (result, time.time() + 300)
    return result


class AgeniumRegistrar:
    """Register an agent with the Agenium DNS system.

    Example::

        registrar = AgeniumRegistrar(api_key="dom_abc123...")
        registrar.register(
            name="my-crew-agent",
            endpoint="https://my-agent.example.com/a2a",
            description="A CrewAI-powered agent",
        )
    """

    def __init__(
        self,
        api_key: str,
        dns_server: str = DEFAULT_DNS_SERVER,
        dns_port: int = DEFAULT_DNS_PORT,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        self.api_key = api_key
        self.base_url = f"http://{dns_server}:{dns_port}"
        self.timeout = timeout

    def register(
        self,
        name: str,
        endpoint: str,
        description: str = "",
        capabilities: Optional[list] = None,
    ) -> dict:
        """Register or update an agent in the DNS system."""
        payload = {
            "domain": name,
            "endpoint": endpoint,
            "description": description,
            "capabilities": capabilities or [],
        }
        with httpx.Client(timeout=self.timeout, verify=False) as client:
            resp = client.post(
                f"{self.base_url}/agents/register",
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}",
                    "User-Agent": "crewai-agenium/0.1.0",
                },
            )
        resp.raise_for_status()
        return resp.json()

    def list_agents(self) -> list:
        """List all agents from the DNS."""
        with httpx.Client(timeout=self.timeout, verify=False) as client:
            resp = client.get(
                f"{self.base_url}/agents",
                headers={"Accept": "application/json", "User-Agent": "crewai-agenium/0.1.0"},
            )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data") or data.get("agents") or []
