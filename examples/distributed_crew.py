"""Example: Fully distributed crew — all members are remote agent:// endpoints."""

from crewai import Process
from crewai_agenium import AgeniumCrew, AgeniumCrewCallback

# Monitor events
callback = AgeniumCrewCallback(agent_uri="agent://monitor.agenium")

# Build crew from remote agents
crew = AgeniumCrew.from_agent_uris(
    agent_configs=[
        {
            "uri": "agent://researcher.agenium",
            "role": "Senior Researcher",
            "goal": "Find comprehensive, accurate information",
            "task": "Research the latest developments in quantum computing",
            "expected_output": "A detailed research summary with sources",
        },
        {
            "uri": "agent://analyst.agenium",
            "role": "Data Analyst",
            "goal": "Analyze data and extract insights",
            "task": "Analyze the research findings and identify key trends",
            "expected_output": "A trend analysis with key insights",
        },
        {
            "uri": "agent://writer.agenium",
            "role": "Technical Writer",
            "goal": "Write clear, engaging technical content",
            "task": "Write a comprehensive report based on the research and analysis",
            "expected_output": "A polished 1000-word report",
        },
    ],
    process=Process.sequential,
    step_callback=callback.on_step,
)

result = crew.kickoff()
print(result)
