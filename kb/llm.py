from pathlib import Path
from typing import Iterator

from kb.config import get_active_provider


def _anthropic_stream(
    messages: list[dict], system: str, api_key: str, model: str
) -> Iterator[str]:
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    with client.messages.stream(
        model=model,
        max_tokens=8192,
        system=system,
        messages=messages,
    ) as s:
        yield from s.text_stream


def _openai_stream(
    messages: list[dict],
    system: str,
    api_key: str,
    model: str,
    base_url: str = None,
) -> Iterator[str]:
    from openai import OpenAI

    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    client = OpenAI(**kwargs)

    full_messages = [{"role": "system", "content": system}, *messages]
    response = client.chat.completions.create(
        model=model,
        messages=full_messages,
        max_tokens=8192,
        stream=True,
    )
    for chunk in response:
        text = chunk.choices[0].delta.content or ""
        if text:
            yield text


def stream(messages: list[dict], system: str, root: Path) -> Iterator[str]:
    """Stream LLM response tokens for the active provider."""
    provider_id, api_key, model = get_active_provider(root)

    if provider_id == "anthropic":
        yield from _anthropic_stream(messages, system, api_key, model)
    elif provider_id == "openai":
        yield from _openai_stream(messages, system, api_key, model)
    elif provider_id == "xai":
        yield from _openai_stream(
            messages, system, api_key, model,
            base_url="https://api.x.ai/v1",
        )
    else:
        raise SystemExit(f"Unknown provider: {provider_id}")


def complete(messages: list[dict], system: str, root: Path) -> str:
    """Return full LLM response as a string (non-streaming)."""
    return "".join(stream(messages, system, root))
