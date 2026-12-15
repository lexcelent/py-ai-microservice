from app.prompts.template import (
    PromptTemplate,
    PromptTemplateError,
)
from app.prompts.chat.v1_0_0 import (
    CHAT_PROMPT_V1_0_0,
)
from app.prompts.chat.v1_1_0 import (
    CHAT_PROMPT_V1_1_0,
)


ACTIVE_CHAT_VERSION = "1.1.0"


_CHAT_PROMPTS: dict[str, PromptTemplate] = {
    CHAT_PROMPT_V1_0_0.version: CHAT_PROMPT_V1_0_0,
    CHAT_PROMPT_V1_1_0.version: CHAT_PROMPT_V1_1_0,
}


def get_chat_prompt(version: str | None = None) -> PromptTemplate:
    selected_version = (
        ACTIVE_CHAT_VERSION
        if version is None
        else version.strip()
    )

    try:
        return _CHAT_PROMPTS[selected_version]
    except KeyError as error:
        available = ", ".join(_CHAT_PROMPTS)
        raise PromptTemplateError(
            f"Неизвестная версия chat: "
            f"{selected_version}. "
            f"Доступны: {available}."
        ) from error


def list_chat_versions() -> tuple[str, ...]:
    return tuple(_CHAT_PROMPTS)