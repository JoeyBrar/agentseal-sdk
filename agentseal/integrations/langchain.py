"""LangChain callback handler that records agent actions to AgentSeal."""

import sys
from typing import Any, Optional
from uuid import UUID

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult

from agentseal import Seal


class AgentSealCallbackHandler(BaseCallbackHandler):
    """Records LangChain LLM calls, tool calls, and chain events to AgentSeal."""

    def __init__(self, seal: Seal, agent: str = "langchain"):
        self.seal = seal
        self.agent = agent

    def _record(self, **kwargs: Any) -> None:
        try:
            self.seal.record(**kwargs)
        except Exception as e:
            print(f"[agentseal] failed to record: {e}", file=sys.stderr)

    def on_llm_start(self, serialized: dict, prompts: list[str], **kwargs: Any) -> None:
        id_list = serialized.get("id") or ["unknown"]
        model = serialized.get("kwargs", {}).get("model_name", id_list[-1])
        self._record(
            agent=self.agent,
            action="llm:start",
            params={"model": model, "prompt_count": len(prompts)},
            reasoning=f"LLM call to {model}",
        )

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        text = ""
        if response.generations and response.generations[0]:
            text = response.generations[0][0].text[:500]
        self._record(
            agent=self.agent,
            action="llm:end",
            params={"output_preview": text},
        )

    def on_tool_start(self, serialized: dict, input_str: str, **kwargs: Any) -> None:
        tool_name = serialized.get("name", "unknown")
        self._record(
            agent=self.agent,
            action=f"tool:{tool_name}",
            params={"input": input_str[:500]},
            reasoning=f"Tool call to {tool_name}",
        )

    def on_tool_end(self, output: str, **kwargs: Any) -> None:
        self._record(
            agent=self.agent,
            action="tool:end",
            params={"output": str(output)[:500]},
        )

    def on_chain_start(self, serialized: dict, inputs: dict, **kwargs: Any) -> None:
        chain_name = serialized.get("id", ["unknown"])[-1]
        self._record(
            agent=self.agent,
            action=f"chain:{chain_name}",
            params={"inputs": str(inputs)[:500]},
        )

    def on_llm_error(self, error: BaseException, **kwargs: Any) -> None:
        self._record(
            agent=self.agent,
            action="llm:error",
            params={"error": str(error)[:500]},
        )

    def on_tool_error(self, error: BaseException, **kwargs: Any) -> None:
        self._record(
            agent=self.agent,
            action="tool:error",
            params={"error": str(error)[:500]},
        )
