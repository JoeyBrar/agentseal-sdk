"""CrewAI + AgentSeal: task and step completions are recorded."""

from crewai import Agent, Task, Crew

from agentseal import Seal
from agentseal.integrations.crewai import AgentSealCrewHook

seal = Seal(api_key="as_sk_...")
hook = AgentSealCrewHook(seal, agent="content-crew")

researcher = Agent(
    role="Researcher",
    goal="Find accurate information",
    backstory="You are an expert researcher.",
)

writer = Agent(
    role="Writer",
    goal="Write clear summaries",
    backstory="You are a technical writer.",
)

research_task = Task(
    description="Research what SHA-256 hash chains are.",
    expected_output="A brief explanation of hash chains.",
    agent=researcher,
)

write_task = Task(
    description="Write a one-paragraph summary from the research.",
    expected_output="A clear paragraph explaining hash chains.",
    agent=writer,
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    **hook.callbacks(),
)

result = crew.kickoff()
print(result)

# Verify the audit trail
print(seal.verify(agent="content-crew"))
