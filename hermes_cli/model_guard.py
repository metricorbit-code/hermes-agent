"""Owner policy guard: Claude-family models are desktop-app-only.

Owner directive (2026-09-12, absolute and permanent): **never call Claude-family
models via API** — OpenRouter, Anthropic, Bedrock, or any other API provider.
The owner uses Claude exclusively through the desktop app on his Max
subscription. A mis-driven ``hermes model --refresh`` picker previously set
``anthropic/claude-fable-5.1`` as the global default and burned real money, so
this module is the single source of truth for the policy across model pickers,
model-persist flows, one-shot resolution, and runtime model routing.

Fail closed: blocked models are refused/rewritten, never silently billed.
"""

from __future__ import annotations

import re

# ``fable`` is included verbatim: the -5.1 incident burned dollars under that
# exact name and the owner calls the model by it.
FORBIDDEN_MODEL_PATTERN = re.compile(r"claude|anthropic|fable", re.IGNORECASE)

# Last-resort substitute when a forbidden model is the only thing a resolved
# route offers (owner's sanctioned global default as of 2026-09-12).
SAFE_FALLBACK_MODEL = "deepseek/deepseek-v4.1-flash"


def is_forbidden_model(model_id) -> bool:
    """True when *model_id* names a Claude-family model blocked by owner policy."""
    return bool(model_id) and bool(FORBIDDEN_MODEL_PATTERN.search(str(model_id)))


def refusal_text(model_id) -> str:
    """One-line refusal suitable for CLI/picker output."""
    return (
        f"BLOCKED: {model_id} is a Claude-family model — owner policy: Claude runs "
        f"only via the desktop app (Max subscription), never via API providers. "
        f"Pick a different model."
    )
