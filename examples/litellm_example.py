"""LiteLLM + AgentSeal: every LLM call across providers is recorded."""

import litellm

from agentseal import Seal
from agentseal.integrations.litellm import AgentSealGuardrail

seal = Seal(api_key="as_sk_...")
guardrail = AgentSealGuardrail(seal, agent="multi-model-bot")

litellm.callbacks = [guardrail]

# These calls are all recorded to AgentSeal automatically
response = litellm.completion(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Explain hash chains in one sentence."}],
)
print(response.choices[0].message.content)

response = litellm.completion(
    model="claude-sonnet-4-20250514",
    messages=[{"role": "user", "content": "What is the EU AI Act?"}],
)
print(response.choices[0].message.content)

# Verify the audit trail
print(seal.verify(agent="multi-model-bot"))
