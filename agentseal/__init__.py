"""AgentSeal Python SDK - cryptographic audit trails for AI agents."""

import functools
import httpx
from typing import Optional

__version__ = "0.1.0"

DEFAULT_BASE_URL = "https://agentseal-api-production.up.railway.app"


class Seal:
    """Client for the AgentSeal API."""

    def __init__(self, api_key: str, base_url: str = DEFAULT_BASE_URL):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10.0,
        )

    def record(
        self,
        agent: str,
        action: str,
        params: Optional[dict] = None,
        reasoning: Optional[str] = None,
        authorized_by: Optional[str] = None,
    ) -> dict:
        """Record an agent action to the hash chain.

        Args:
            agent: Identifier for the agent (e.g. "finance-bot-03")
            action: Action type (e.g. "email:send", "db:query", "api:call")
            params: Action parameters (e.g. {"to": "user@example.com"})
            reasoning: Why the agent decided to take this action
            authorized_by: Who/what authorized this action (e.g. "policy:auto_pay")

        Returns:
            dict with id, sequence, entry_hash, parent_hash, chain_position
        """
        payload = {
            "agent_id": agent,
            "action_type": action,
            "action_params": params or {},
            "reasoning": reasoning,
            "authorization": {"authorized_by": authorized_by} if authorized_by else None,
        }
        resp = self._client.post("/v1/entries", json=payload)
        resp.raise_for_status()
        return resp.json()

    def query(
        self,
        agent: Optional[str] = None,
        action_type: Optional[str] = None,
        since: Optional[str] = None,
        until: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """Query recorded entries with optional filters."""
        params = {"limit": limit}
        if agent:
            params["agent_id"] = agent
        if action_type:
            params["action_type"] = action_type
        if since:
            params["since"] = since
        if until:
            params["until"] = until

        resp = self._client.get("/v1/entries", params=params)
        resp.raise_for_status()
        return resp.json()

    def verify(self, agent: Optional[str] = None) -> dict:
        """Verify hash chain integrity.

        Returns:
            {"valid": True, "entries_verified": N} or
            {"valid": False, "broken_at_sequence": N, "reason": "..."}
        """
        params = {}
        if agent:
            params["agent_id"] = agent
        resp = self._client.post("/v1/verify", params=params)
        resp.raise_for_status()
        return resp.json()

    def track(self, func=None, *, agent: str = "default", action: Optional[str] = None):
        """Decorator to automatically record function calls.

        Usage:
            @seal.track(agent="my-bot")
            def send_email(to, subject, body):
                ...
        """
        def decorator(fn):
            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                result = fn(*args, **kwargs)
                self.record(
                    agent=agent,
                    action=action or f"{fn.__module__}:{fn.__name__}",
                    params={"args": str(args)[:500], "kwargs": str(kwargs)[:500]},
                    reasoning=f"Auto-tracked call to {fn.__name__}",
                )
                return result
            return wrapper

        if func is not None:
            return decorator(func)
        return decorator

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
