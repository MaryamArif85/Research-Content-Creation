from dataclasses import dataclass
import os
import time
from typing import Iterator, Optional
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()


@dataclass(frozen=True)
class ModelSlot:
    provider: str   # "groq" or "gemini"
    model: str      # e.g. "groq/openai/gpt-oss-120b" or "gemini/gemini-3.6-flash"
    api_key: str
    key_label: str


class RotatingLLMManager:
    """Builds round-robin CrewAI LLM instances across 2 Groq keys and 2 Gemini keys."""

    def __init__(self, temperature: float = 0.4) -> None:
        self.temperature = temperature
        self.slots: list[ModelSlot] = self._build_slots()
        if not self.slots:
            raise ValueError(
                "No valid API keys found. Set GROQ_API_KEY_1/2 and/or GEMINI_API_KEY_1/2 in .env."
            )
        self._cycle: Iterator[ModelSlot] = self._round_robin_slots(self.slots)

    @staticmethod
    def _collect_keys(prefix: str) -> list[tuple[str, str]]:
        keys: list[tuple[str, str]] = []
        for idx in (1, 2):
            val = os.getenv(f"{prefix}_{idx}", "").strip()
            if val:
                keys.append((f"{prefix}_{idx}", val))
        fallback = os.getenv(prefix, "").strip()
        if fallback and all(existing != fallback for _, existing in keys):
            keys.append((prefix, fallback))
        return keys

    def _build_slots(self) -> list[ModelSlot]:
        groq_keys = self._collect_keys("GROQ_API_KEY")
        gemini_keys = self._collect_keys("GEMINI_API_KEY")

        groq_models = [
            m.strip()
            for m in os.getenv("GROQ_MODELS", "groq/openai/gpt-oss-120b").split(",")
            if m.strip()
        ]
        gemini_models = [
            m.strip()
            for m in os.getenv(
                "GEMINI_MODELS",
                "gemini/gemini-3.6-flash,gemini/gemini-2.5-flash",
            ).split(",")
            if m.strip()
        ]

        groq_slots = [
            ModelSlot(provider="groq", model=model, api_key=key, key_label=label)
            for model in groq_models
            for label, key in groq_keys
        ]
        gemini_slots = [
            ModelSlot(provider="gemini", model=model, api_key=key, key_label=label)
            for model in gemini_models
            for label, key in gemini_keys
        ]

        # Interleave Groq and Gemini slots so consecutive agents spread load
        interleaved: list[ModelSlot] = []
        max_len = max(len(groq_slots), len(gemini_slots))
        for i in range(max_len):
            if i < len(groq_slots):
                interleaved.append(groq_slots[i])
            if i < len(gemini_slots):
                interleaved.append(gemini_slots[i])
        return interleaved

    @staticmethod
    def _round_robin_slots(slots: list[ModelSlot]) -> Iterator[ModelSlot]:
        idx = 0
        while True:
            yield slots[idx % len(slots)]
            idx += 1

    def slot_to_llm(self, slot: ModelSlot) -> LLM:
        return LLM(
            model=slot.model,
            api_key=slot.api_key,
            temperature=self.temperature,
        )

    def next_llm(self) -> tuple[ModelSlot, LLM]:
        slot = next(self._cycle)
        return slot, self.slot_to_llm(slot)

    def fallback_llms(self, exclude_model: Optional[str] = None) -> list[tuple[ModelSlot, LLM]]:
        """Return remaining slots (preferring Gemini models when Groq hits rate limits)."""
        ordered = sorted(
            self.slots,
            key=lambda s: (0 if s.provider == "gemini" else 1, s.model, s.key_label),
        )
        return [
            (slot, self.slot_to_llm(slot))
            for slot in ordered
            if exclude_model is None or slot.model != exclude_model
        ]


def get_llm_manager(temperature: float = 0.4) -> RotatingLLMManager:
    return RotatingLLMManager(temperature=temperature)


def get_llm() -> LLM:
    """Return the first rotated LLM for simple single-LLM callers."""
    _, llm = get_llm_manager().next_llm()
    return llm


def is_retryable_llm_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    retry_signals = (
        "ratelimit",
        "rate limit",
        "429",
        "tokens per minute",
        "tpm",
        "quota",
        "resource_exhausted",
        "too many requests",
        "service unavailable",
        "503",
        "timeout",
    )
    return any(signal in msg for signal in retry_signals)


def run_with_rotation_fallback(
    run_fn,
    manager: Optional[RotatingLLMManager] = None,
    backoff_seconds: float = 2.0,
):
    """Execute a crew-building/running function and rotate across keys/models on rate limits."""
    mgr = manager or get_llm_manager()
    attempts: list[tuple[ModelSlot, LLM]] = []

    # Primary pass: use rotated slots across the crew
    first_slot, first_llm = mgr.next_llm()
    attempts.append((first_slot, first_llm))
    attempts.extend(mgr.fallback_llms())

    last_exc: Optional[Exception] = None
    for attempt_num, (slot, llm) in enumerate(attempts, start=1):
        try:
            return run_fn(mgr, slot, llm)
        except Exception as exc:
            last_exc = exc
            if not is_retryable_llm_error(exc) or attempt_num == len(attempts):
                raise
            time.sleep(backoff_seconds)

    if last_exc:
        raise last_exc