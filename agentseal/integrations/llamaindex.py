"""LlamaIndex callback handler that records LLM and retrieval events to AgentSeal."""

import sys
from typing import Any, Optional

from llama_index.core.callbacks import CBEventType, CallbackManager
from llama_index.core.callbacks.base_handler import BaseCallbackHandler

from agentseal import Seal


class AgentSealCallbackHandler(BaseCallbackHandler):
    """Records LlamaIndex LLM calls, retrievals, and query events to AgentSeal."""

    def __init__(self, seal: Seal, agent: str = "llamaindex"):
        super().__init__(event_starts_to_ignore=[], event_ends_to_ignore=[])
        self.seal = seal
        self.agent = agent

    def _record(self, **kwargs: Any) -> None:
        try:
            self.seal.record(**kwargs)
        except Exception as e:
            print(f"[agentseal] failed to record: {e}", file=sys.stderr)

    def start_trace(self, trace_id: Optional[str] = None) -> None:
        pass

    def end_trace(
        self, trace_id: Optional[str] = None, trace_map: Optional[dict] = None
    ) -> None:
        pass

    def on_event_start(
        self,
        event_type: CBEventType,
        payload: Optional[dict] = None,
        event_id: str = "",
        parent_id: str = "",
        **kwargs: Any,
    ) -> str:
        action = self._event_action(event_type, "start")
        params = self._extract_params(payload)
        self._record(
            agent=self.agent,
            action=action,
            params=params,
            reasoning=f"LlamaIndex {event_type.value}",
        )
        return event_id

    def on_event_end(
        self,
        event_type: CBEventType,
        payload: Optional[dict] = None,
        event_id: str = "",
        **kwargs: Any,
    ) -> None:
        action = self._event_action(event_type, "end")
        params = self._extract_params(payload)
        self._record(
            agent=self.agent,
            action=action,
            params=params,
        )

    def _event_action(self, event_type: CBEventType, phase: str) -> str:
        return f"{event_type.value}:{phase}"

    def _extract_params(self, payload: Optional[dict]) -> dict:
        if not payload:
            return {}
        result = {}
        for key, value in payload.items():
            result[key] = str(value)[:500]
        return result
