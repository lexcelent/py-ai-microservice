from app.prompts.chat.registry import (
    get_chat_prompt,
    list_chat_versions,
)

CHAT_PROMPT = get_chat_prompt()

__all__ = [
    "CHAT_PROMPT",
    "get_chat_prompt",
    "list_chat_versions"
]
