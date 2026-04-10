import json
import os
from pathlib import Path

GLOBAL_CONFIG_DIR = Path.home() / ".config" / "kb"
GLOBAL_KEYS_FILE = GLOBAL_CONFIG_DIR / "keys.json"

PROVIDERS = {
    "anthropic": {
        "name": "Anthropic (Claude)",
        "env": "ANTHROPIC_API_KEY",
        "default_model": "claude-sonnet-4-6",
    },
    "openai": {
        "name": "OpenAI (GPT-4o)",
        "env": "OPENAI_API_KEY",
        "default_model": "gpt-4o",
    },
    "xai": {
        "name": "xAI (Grok)",
        "env": "XAI_API_KEY",
        "default_model": "grok-3",
    },
}


def find_kb_root(start: Path = None) -> Path | None:
    """Walk up from start looking for a .kb/ directory."""
    start = (start or Path.cwd()).resolve()
    for parent in [start, *start.parents]:
        if (parent / ".kb").is_dir():
            return parent
    return None


def load_project_config(root: Path) -> dict:
    f = root / ".kb" / "config.json"
    return json.loads(f.read_text()) if f.exists() else {}


def save_project_config(root: Path, config: dict):
    f = root / ".kb" / "config.json"
    f.write_text(json.dumps(config, indent=2))


def load_keys() -> dict:
    """Load keys from disk, then layer in environment variables."""
    keys = {}
    if GLOBAL_KEYS_FILE.exists():
        keys = json.loads(GLOBAL_KEYS_FILE.read_text())
    for pid, info in PROVIDERS.items():
        env_val = os.environ.get(info["env"])
        if env_val and pid not in keys:
            keys[pid] = env_val
    return keys


def save_keys(keys: dict):
    GLOBAL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    GLOBAL_KEYS_FILE.write_text(json.dumps(keys, indent=2))
    try:
        GLOBAL_KEYS_FILE.chmod(0o600)
    except Exception:
        pass  # Windows doesn't support chmod; skip silently


def get_active_provider(root: Path) -> tuple[str, str, str]:
    """Return (provider_id, api_key, model) for the current KB."""
    project = load_project_config(root)
    keys = load_keys()

    provider_id = project.get("provider")
    if not provider_id:
        # Auto-detect: use first provider we have a key for
        for p in ["anthropic", "openai", "xai"]:
            if p in keys:
                provider_id = p
                break

    if not provider_id:
        raise SystemExit(
            "No API key found. Run `kb key` to add one, "
            "or set ANTHROPIC_API_KEY / OPENAI_API_KEY / XAI_API_KEY in your environment."
        )

    if provider_id not in keys:
        raise SystemExit(
            f"Provider '{provider_id}' is configured but has no key. Run `kb key`."
        )

    model = project.get("model") or PROVIDERS[provider_id]["default_model"]
    return provider_id, keys[provider_id], model
