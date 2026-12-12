from app.prompts.summary.registry import (
    get_summary_prompt,
    list_summary_versions,
)


SUMMARY_PROMPT = get_summary_prompt()


__all__ = [
    "SUMMARY_PROMPT",
    "get_summary_prompt",
    "list_summary_versions",
]
