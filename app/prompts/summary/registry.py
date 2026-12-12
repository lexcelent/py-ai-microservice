from app.prompts.template import (
    PromptTemplate,
    PromptTemplateError,
)
from app.prompts.summary.v1_0_0 import (
    SUMMARY_PROMPT_V1_0_0,
)
from app.prompts.summary.v1_1_0 import (
    SUMMARY_PROMPT_V1_1_0,
)


ACTIVE_SUMMARY_VERSION = "1.1.0"


_SUMMARY_PROMPTS: dict[str, PromptTemplate] = {
    SUMMARY_PROMPT_V1_0_0.version: SUMMARY_PROMPT_V1_0_0,
    SUMMARY_PROMPT_V1_1_0.version: SUMMARY_PROMPT_V1_1_0,
}


def get_summary_prompt(version: str | None = None) -> PromptTemplate:
    selected_version = (
        ACTIVE_SUMMARY_VERSION if version is None
        else version.strip()
    )

    try:
        return _SUMMARY_PROMPTS[selected_version]
    except KeyError as err:
        available = ", ".join(_SUMMARY_PROMPTS)
        raise PromptTemplateError(
            f"Неизвестная версия summary: {selected_version}. "
            f"Доступны: {available}"
        ) from err
    

def list_summary_versions() -> tuple[str, ...]:
    return tuple(_SUMMARY_PROMPTS)

