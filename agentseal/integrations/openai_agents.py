"""OpenAI Agents SDK guardrail that records agent actions to AgentSeal."""

from __future__ import annotations

import sys
from typing import Any

from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    input_guardrail,
    output_guardrail,
)

from agentseal import Seal


class AgentSealGuardrail:
    """Records OpenAI Agents SDK inputs and outputs to AgentSeal.

    Attach as input/output guardrails on any Agent to get a full
    audit trail of what the agent received and produced.
    """

    def __init__(self, seal: Seal, agent_name: str = "openai-agent"):
        self.seal = seal
        self.agent_name = agent_name

        @input_guardrail
        async def _record_input(
            ctx: RunContextWrapper[Any], agent: Agent, input: str | list
        ) -> GuardrailFunctionOutput:
            text = input if isinstance(input, str) else str(input)[:500]
            try:
                self.seal.record(
                    agent=self.agent_name,
                    action="agent:input",
                    params={"input": text[:500], "agent": agent.name},
                    reasoning=f"Input received by {agent.name}",
                )
            except Exception as e:
                print(f"[agentseal] failed to record: {e}", file=sys.stderr)
            return GuardrailFunctionOutput(output_info=None, tripwire_triggered=False)

        @output_guardrail
        async def _record_output(
            ctx: RunContextWrapper[Any], agent: Agent, output: Any
        ) -> GuardrailFunctionOutput:
            text = str(output)[:500]
            try:
                self.seal.record(
                    agent=self.agent_name,
                    action="agent:output",
                    params={"output": text, "agent": agent.name},
                    reasoning=f"Output produced by {agent.name}",
                )
            except Exception as e:
                print(f"[agentseal] failed to record: {e}", file=sys.stderr)
            return GuardrailFunctionOutput(output_info=None, tripwire_triggered=False)

        self.record_input = _record_input
        self.record_output = _record_output

    def guardrails(self) -> dict:
        """Return guardrails ready to spread into Agent() kwargs."""
        return {
            "input_guardrails": [self.record_input],
            "output_guardrails": [self.record_output],
        }
