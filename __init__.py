"""AI Power Grid provider profile (community plugin, not an official AIPG project)."""

from providers import register_provider
from providers.base import ProviderProfile


aipg = ProviderProfile(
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
