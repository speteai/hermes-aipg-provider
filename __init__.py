"""AI Power Grid provider profile (community plugin, not an official AIPG project)."""

import threading

from providers import register_provider
from providers.base import ProviderProfile

# gpt-oss-120b sometimes says a step is done without having called the tool for it. A short note directly
# after the last tool result helps; the same text in the system prompt did not (measured 2026-12-22, README).
REMINDER_MODELS = ("gpt-oss-120b",)
TOOL_REMINDER = (
    "Automatic note, not written by the user: before your final answer, go through every step the user asked for. "
    "A step is done only if one of your tool calls did it. If a file was requested and no tool call wrote it, "
    "call the tool now. Never say that something was saved, written or sent without a tool call that did it."
)


class AipgProfile(ProviderProfile):
    """Adds TOOL_REMINDER to a request whose last message is a tool result, for REMINDER_MODELS only.

    Hermes hands the messages to prepare_messages() without the model name, and the model name to
    build_api_kwargs_extras() right after it in the same thread; so the first keeps the messages for the
    second. The note goes into the one request and never into the stored conversation.
    """

    _pending = threading.local()

    def prepare_messages(self, messages):
        self._pending.messages = messages
        return messages

    def build_api_kwargs_extras(self, *, reasoning_config=None, **context):
        # taken out every time: auxiliary requests come here without prepare_messages()
        messages = self._pending.__dict__.pop("messages", None)
        last = messages[-1] if messages else None
        if context.get("model") in REMINDER_MODELS and isinstance(last, dict) and last.get("role") == "tool":
            return {}, {"messages": [*messages, {"role": "user", "content": TOOL_REMINDER}]}
        return {}, {}


aipg = AipgProfile(
    name="aipg", aliases=("ai-power-grid", "aipowergrid"), display_name="AI Power Grid",
    description="AI Power Grid — open models served by independent GPU operators (community plugin)",
    signup_url="https://aipowergrid.io", env_vars=("AIPG_API_KEY", "AIPG_BASE_URL"),
    base_url="https://api.aipowergrid.io/v1", auth_type="api_key",
    # No default_aux_model: which models are online changes with the operators' workers, so a fixed id
    # goes stale (qwen38-flash-next-nvfp4 was offline from 2026-11-28). Empty = auxiliary tasks use the main model.
    # fallback_models only fill the /model picker when the live list cannot be fetched.
    fallback_models=("qwen38-flash-next-nvfp4", "qwen4-35b-a3b", "gpt-oss-120b"),
)

register_provider(aipg)
