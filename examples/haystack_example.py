"""Haystack + AgentSeal: pipeline component runs are recorded."""

from haystack import Pipeline
from haystack.components.generators import OpenAIGenerator

from agentseal import Seal
from agentseal.integrations.haystack import AgentSealTracer

seal = Seal(api_key="as_sk_...")
tracer = AgentSealTracer(seal, agent="haystack-bot")

pipe = Pipeline()
pipe.add_component("llm", OpenAIGenerator(model="gpt-4o-mini"))
pipe.run({"llm": {"prompt": "Explain hash chains in one sentence."}})

print(seal.verify(agent="haystack-bot"))
