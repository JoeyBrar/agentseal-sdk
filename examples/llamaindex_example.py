"""LlamaIndex + AgentSeal: LLM and retrieval events are recorded."""

from llama_index.core import Settings
from llama_index.core.callbacks import CallbackManager
from llama_index.core.llms import MockLLM

from agentseal import Seal
from agentseal.integrations.llamaindex import AgentSealCallbackHandler

seal = Seal(api_key="as_sk_...")
handler = AgentSealCallbackHandler(seal, agent="index-bot")

Settings.callback_manager = CallbackManager([handler])
Settings.llm = MockLLM()

print(seal.verify(agent="index-bot"))
