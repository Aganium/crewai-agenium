# crewai-agenium

CrewAI integration for the **Agenium agent:// protocol** — build truly distributed AI crews across the agent network.

## Install

```bash
pip install crewai-agenium
```

## Quick Start

```python
from crewai_agenium import AgeniumAgent, AgeniumTask, AgeniumCrew

# Create agents from remote agent:// endpoints
researcher = AgeniumAgent(agent_uri="agent://researcher.agenium")
writer = AgeniumAgent(agent_uri="agent://writer.agenium")

# Build a distributed crew
crew = AgeniumCrew.from_agent_uris([
    {"uri": "agent://researcher.agenium", "task": "Research AI trends"},
    {"uri": "agent://writer.agenium", "task": "Write a report"},
])
result = crew.kickoff()
```

## Components

| Class | Description |
|-------|-------------|
| `AgeniumTool` | Use agent:// endpoints as CrewAI tools |
| `AgeniumAgent` | Wrap agent:// as a CrewAI Agent |
| `AgeniumTask` | Delegate tasks to remote agents |
| `AgeniumCrew` | Distributed crew across agent:// network |
| `AgeniumRegistrar` | Register agents with DNS (API key: `dom_...`) |
| `AgeniumCrewCallback` | Stream crew events to a monitoring agent |

## Auto-Discovery

```python
# Build crew from all agents with "research" capability
crew = AgeniumCrew.discover_and_build(
    capability_filter="research",
    task_description="Research quantum computing advances",
)
```

## Hybrid Crews

Mix local and remote agents — see `examples/hybrid_crew.py`.

## License

MIT
