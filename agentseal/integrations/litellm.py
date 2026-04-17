"""LiteLLM callback that records LLM calls to AgentSeal."""

import sys
from typing import Any, Optional

from litellm.integrations.custom_logger import CustomLogger

from agentseal import Seal


class AgentSealGuardrail(CustomLogger):
    """LiteLLM custom logger that records every LLM call to AgentSeal."""

    def __init__(self, seal: Seal, agent: str = "litellm"):
        self.seal = seal
        self.agent = agent

    def _record(self, **kwargs: Any) -> None:
        try:
            self.seal.record(**kwargs)
        except Exception as e:
            print(f"[agentseal] failed to record: {e}", file=sys.stderr)

    def log_success_event(self, kwargs: dict, response_obj: Any, start_time: Any, end_time: Any) -> None:
        model = kwargs.get("model", "unknown")
        messages = kwargs.get("messages", [])

        prompt_preview = ""
        if messages:
            last = messages[-1]
            prompt_preview = (last.get("content", "") or "")[:300]

        output = ""
        choices = getattr(response_obj, "choices", [])
        if choices:
            msg = getattr(choices[0], "message", None)
            if msg:
                output = (getattr(msg, "content", "") or "")[:500]

        usage = getattr(response_obj, "usage", None)
        tokens = {}
        if usage:
            tokens = {
                "prompt_tokens": getattr(usage, "prompt_tokens", 0),
                "completion_tokens": getattr(usage, "completion_tokens", 0),
            }

        self._record(
            agent=self.agent,
            action="llm:call",
            params={
                "model": model,
                "prompt_preview": prompt_preview,
                "output_preview": output,
                **tokens,
            },
            reasoning=f"LLM call to {model}",
        )

    def log_failure_event(self, kwargs: dict, response_obj: Any, start_time: Any, end_time: Any) -> None:
        model = kwargs.get("model", "unknown")
        error = kwargs.get("exception", "unknown error")

        self._record(
            agent=self.agent,
            action="llm:error",
            params={"model": model, "error": str(error)[:500]},
            reasoning=f"LLM call to {model} failed",
        )
