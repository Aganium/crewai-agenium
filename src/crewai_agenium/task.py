"""AgeniumTask — delegate tasks to remote agents."""

from __future__ import annotations

from typing import Any, Optional

from crewai import Task

from .agent import AgeniumAgent


class AgeniumTask(Task):
    """A CrewAI Task that targets a remote agent:// endpoint.

    Example::

        from crewai_agenium import AgeniumAgent, AgeniumTask

        agent = AgeniumAgent(agent_uri="agent://writer.agenium")
        task = AgeniumTask(
            description="Write a blog post about AI safety",
            agent=agent,
            expected_output="A 500-word blog post",
        )
    """

    @classmethod
    def for_agent(
        cls,
        agent_uri: str,
        description: str,
        expected_output: str = "Task result",
        **kwargs: Any,
    ) -> "AgeniumTask":
        """Convenience: create task + agent in one call."""
        agent = AgeniumAgent(agent_uri=agent_uri)
        return cls(
            description=description,
            expected_output=expected_output,
            agent=agent,
            **kwargs,
        )
