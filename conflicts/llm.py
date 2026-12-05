"""Thin, provider-agnostic LLM client.

Providers
---------
anthropic          Anthropic Messages API            (env: ANTHROPIC_API_KEY)
openai             OpenAI Chat Completions API       (env: OPENAI_API_KEY)
openai_compatible  Any OpenAI-compatible server, e.g. Ollama, vLLM, LM Studio,
                   or Gemini's OpenAI endpoint       (env: OPENAI_COMPAT_BASE_URL,
                                                           OPENAI_COMPAT_API_KEY)
mock               Offline canned answers, for testing the pipeline only.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

PROVIDERS = ("anthropic", "openai", "openai_compatible", "mock")


@dataclass
class LLMResponse:
    text: str
    model_reported: str
    usage: dict = field(default_factory=dict)
    stop_reason: str | None = None
    temperature_used: float | None = None
    notes: list[str] = field(default_factory=list)


class LLMClient:
    def __init__(self, provider: str, model: str, temperature: float | None = 0.0,
                 max_tokens: int = 2048, base_url: str | None = None):
        if provider not in PROVIDERS:
            raise SystemExit(f"Unknown provider '{provider}'. Choose from: {', '.join(PROVIDERS)}")
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.base_url = base_url
        self._client = self._make_client()

    # ------------------------------------------------------------------ setup
    def _make_client(self):
        if self.provider == "anthropic":
            import anthropic
            if not os.environ.get("ANTHROPIC_API_KEY"):
                raise SystemExit("ANTHROPIC_API_KEY is not set (see .env.example).")
            return anthropic.Anthropic(max_retries=4)
        if self.provider == "openai":
            import openai
            if not os.environ.get("OPENAI_API_KEY"):
                raise SystemExit("OPENAI_API_KEY is not set (see .env.example).")
            return openai.OpenAI(max_retries=4)
        if self.provider == "openai_compatible":
            import openai
            base_url = self.base_url or os.environ.get("OPENAI_COMPAT_BASE_URL")
            if not base_url:
                raise SystemExit("Set --base-url or OPENAI_COMPAT_BASE_URL for provider openai_compatible.")
            self.base_url = base_url
            return openai.OpenAI(base_url=base_url,
                                 api_key=os.environ.get("OPENAI_COMPAT_API_KEY", "not-needed"),
                                 max_retries=4)
        return None  # mock

    # ------------------------------------------------------------------- call
    def complete(self, system: str, user: str) -> LLMResponse:
        if self.provider == "anthropic":
            return self._anthropic(system, user)
        if self.provider in ("openai", "openai_compatible"):
            return self._openai(system, user)
        return _mock_response(user, self.model)

    def _anthropic(self, system: str, user: str) -> LLMResponse:
        # Since Anthropic API version 2026-10-21, temperature/top_p/top_k are no longer accepted
        # (any value returns HTTP 400), so sampling cannot be fixed. We therefore send no
        # sampling parameters and record that the provider default was used.
        resp = self._client.messages.create(
            model=self.model, max_tokens=self.max_tokens, system=system,
            messages=[{"role": "user", "content": user}])
        text = "".join(block.text for block in resp.content if getattr(block, "type", "") == "text")
        notes = []
        if self.temperature is not None:
            notes.append("Anthropic API does not accept sampling parameters; provider default sampling used.")
        return LLMResponse(
            text=text,
            model_reported=resp.model,
            usage={"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens},
            stop_reason=resp.stop_reason,
            temperature_used=None,
            notes=notes,
        )

    def _openai(self, system: str, user: str) -> LLMResponse:
        import openai
        notes: list[str] = []
        kwargs = dict(model=self.model,
                      messages=[{"role": "system", "content": system},
                                {"role": "user", "content": user}])
        # The official API uses max_completion_tokens; most compatible servers use max_tokens.
        kwargs["max_completion_tokens" if self.provider == "openai" else "max_tokens"] = self.max_tokens
        temperature = self.temperature
        if temperature is not None:
            kwargs["temperature"] = temperature
        try:
            resp = self._client.chat.completions.create(**kwargs)
        except openai.BadRequestError as err:
            # Some reasoning models reject a custom temperature: retry once with the default.
            if temperature is not None and "temperature" in str(err).lower():
                kwargs.pop("temperature")
                temperature = None
                notes.append("Model rejected a custom temperature; used the provider default.")
                resp = self._client.chat.completions.create(**kwargs)
            else:
                raise
        choice = resp.choices[0]
        usage = {}
        if resp.usage is not None:
            usage = {"input_tokens": resp.usage.prompt_tokens, "output_tokens": resp.usage.completion_tokens}
        return LLMResponse(
            text=choice.message.content or "",
            model_reported=resp.model,
            usage=usage,
            stop_reason=choice.finish_reason,
            temperature_used=temperature,
            notes=notes,
        )


def _mock_response(prompt: str, model: str) -> LLMResponse:
    """Deterministic fake output in the requested format (for offline tests only)."""
    answer = {
        "conflicting_claim": "MOCK: Method X improves performance on benchmark Y.",
        "conflict_type": "replication_failure",
        "explanation": "MOCK: Paper A reports an improvement. Paper B does not find it when re-testing.",
    }
    body = json.dumps(answer)
    if "<answer>" in prompt:
        body = f"<analysis>MOCK analysis.</analysis>\n<answer>\n{body}\n</answer>"
    return LLMResponse(text=body, model_reported=f"mock:{model}", usage={}, stop_reason="mock",
                       temperature_used=0.0)
