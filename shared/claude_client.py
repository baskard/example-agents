"""Shared Claude API client used by all SDLC agents."""

import anthropic

MODEL = "claude-opus-4-8"
MAX_TOKENS = 8192


def _get_client() -> anthropic.Anthropic:
    """Return an Anthropic client (reads ANTHROPIC_API_KEY from the environment)."""
    return anthropic.Anthropic()


def call_claude(system_prompt: str, user_message: str) -> str:
    """Single-turn Claude call.  Returns the assistant's text response."""
    client = _get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        thinking={"type": "adaptive"},
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    # Extract the text from the response content blocks
    text_blocks = [block.text for block in response.content if block.type == "text"]
    return "\n".join(text_blocks)


def call_claude_with_history(
    system_prompt: str,
    messages: list[dict],
) -> str:
    """Multi-turn Claude call.

    Args:
        system_prompt: The system prompt.
        messages: List of {"role": "user"|"assistant", "content": str} dicts
                  representing the full conversation history.

    Returns:
        The assistant's text response for the final turn.
    """
    client = _get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        thinking={"type": "adaptive"},
        system=system_prompt,
        messages=messages,
    )
    text_blocks = [block.text for block in response.content if block.type == "text"]
    return "\n".join(text_blocks)
