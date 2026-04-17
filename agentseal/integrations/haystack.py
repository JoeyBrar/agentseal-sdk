"""Haystack content tracing callback that records pipeline events to AgentSeal."""

import sys
from typing import Any, Optional

from haystack import default_from_dict, default_to_dict
from haystack.tracing import Tracer, Span

from agentseal import Seal


class AgentSealSpan(Span):
    """A span that records its completion to AgentSeal."""

    def __init__(self, seal: Seal, agent: str, operation: str):
        self.seal = seal
        self.agent = agent
        self.operation = operation
        self._tags: dict[str, Any] = {}
        self._content: dict[str, Any] = {}

    def set_tag(self, key: str, value: Any) -> None:
        self._tags[key] = value

    def set_content_tag(self, key: str, value: Any) -> None:
        self._content[key] = value

    def raw_span(self) -> Any:
        return None

    def get_correlation_data_for_logs(self) -> dict[str, Any]:
        return {}


class AgentSealTracer(Tracer):
    """Haystack tracer that records pipeline component runs to AgentSeal."""

    def __init__(self, seal: Seal, agent: str = "haystack"):
        self.seal = seal
        self.agent = agent

    def trace(self, operation_name: str, parent_span: Optional[Span] = None) -> Span:
        return AgentSealSpan(self.seal, self.agent, operation_name)

    def current_span(self) -> Optional[Span]:
        return None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def flush(self) -> None:
        pass

    def _record_span(self, span: AgentSealSpan) -> None:
        params = {**span._tags, **{k: str(v)[:300] for k, v in span._content.items()}}
        try:
            self.seal.record(
                agent=self.agent,
                action=f"pipeline:{span.operation}",
                params=params,
                reasoning=f"Haystack component: {span.operation}",
            )
        except Exception as e:
            print(f"[agentseal] failed to record: {e}", file=sys.stderr)
