"""OpenAI Agents SDK + AgentSeal: agent inputs and outputs are recorded."""

import asyncio
from agents import Agent, Runner

from agentseal import Seal
from agentseal.integrations.openai_agents import AgentSealGuardrail

seal = Seal(api_key="as_sk_...")
guardrail = AgentSealGuardrail(seal, agent_name="support-bot")

agent = Agent(
    name="Support Agent",
    instructions="You are a helpful support agent. Answer questions clearly.",
    **guardrail.guardrails(),
)


async def main():
    result = await Runner.run(agent, "How do hash chains work?")
    print(result.final_output)

    # Verify the audit trail
    print(seal.verify(agent="support-bot"))


asyncio.run(main())
