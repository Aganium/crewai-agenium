"""Example: Hybrid crew — mix local CrewAI agents with remote agent:// agents."""

from crewai import Agent, Crew, Task, Process
from crewai_agenium import AgeniumAgent, AgeniumTask, AgeniumTool

# Remote agent from Agenium network
remote_researcher = AgeniumAgent(
    agent_uri="agent://researcher.agenium",
    role="Remote Researcher",
    goal="Find information using the Agenium agent network",
)

# Local agent with a remote tool
search_tool = AgeniumTool(
    agent_uri="agent://search.agenium",
    name="Agenium Search",
    description="Search using Agenium's search agent",
)

local_analyst = Agent(
    role="Local Analyst",
    goal="Analyze information and provide insights",
    backstory="An experienced data analyst",
    tools=[search_tool],
    verbose=True,
)

# Tasks
research_task = Task(
    description="Research recent advances in renewable energy",
    expected_output="Key findings with sources",
    agent=remote_researcher,
)

analysis_task = Task(
    description="Analyze the research and provide actionable recommendations",
    expected_output="3-5 actionable recommendations",
    agent=local_analyst,
)

# Hybrid crew
crew = Crew(
    agents=[remote_researcher, local_analyst],
    tasks=[research_task, analysis_task],
    process=Process.sequential,
    verbose=True,
)

result = crew.kickoff()
print(result)
