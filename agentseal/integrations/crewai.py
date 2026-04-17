"""CrewAI hook that records task and step events to AgentSeal."""

import sys
from typing import Any

from agentseal import Seal


class AgentSealCrewHook:
    """Drop-in CrewAI callback that records task completions and step outputs."""

    def __init__(self, seal: Seal, agent: str = "crewai"):
        self.seal = seal
        self.agent = agent

    def _record(self, **kwargs: Any) -> None:
        try:
            self.seal.record(**kwargs)
        except Exception as e:
            print(f"[agentseal] failed to record: {e}", file=sys.stderr)

    def task_callback(self, output: Any) -> None:
        """Called by CrewAI after each task completes."""
        description = getattr(output, "description", None) or ""
        raw = getattr(output, "raw", None) or str(output)

        self._record(
            agent=self.agent,
            action="task:complete",
            params={
                "description": description[:500],
                "output": raw[:500],
            },
            reasoning=f"CrewAI task completed: {description[:200]}",
        )

    def step_callback(self, output: Any) -> None:
        """Called by CrewAI after each agent step."""
        text = getattr(output, "text", None) or str(output)
        tool = getattr(output, "tool", None)

        params = {"output": text[:500]}
        if tool:
            params["tool"] = tool

        self._record(
            agent=self.agent,
            action=f"step:{tool or 'thought'}",
            params=params,
            reasoning=f"CrewAI agent step",
        )

    def callbacks(self) -> dict:
        """Return a dict of callbacks ready to pass to CrewAI Crew()."""
        return {
            "task_callback": self.task_callback,
            "step_callback": self.step_callback,
        }
