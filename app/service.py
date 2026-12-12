from dataclasses import dataclass
from time import perf_counter

from app.llm.client import LLMClient, Message
from app.llm.errors import LLMClientError
from app.prompts.summary import SUMMARY_PROMPT


DEVELOPER_INSTRUCTION = SUMMARY_PROMPT.render(response_language="русском")


class ServiceError(RuntimeError):
    pass


@dataclass(frozen=True)
class Summary:
    text: str
    model: str
    prompt_id: str
    prompt_version: str
    elapsed_seconds: float
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    response_id: str


class Service:
    def __init__(self, llm_client: LLMClient) -> None:
        self._llm_client = llm_client

    def summarize(self, user_text: str) -> Summary:
        text = user_text.strip()
        if not text:
            raise ServiceError("Обращение не должно быть пустым.")
        
        started_at = perf_counter()
        try:
            llm_result = self._llm_client.generate(self._build_messages(text))
        except LLMClientError as err:
            raise ServiceError(f"Не удалось получить ответ модели: {err}") from err
        elapsed_seconds = perf_counter() - started_at

        if llm_result.finish_reason == "length":
            raise ServiceError("Ответ модели остановлен из-за ограничения длины.")
        
        if llm_result.finish_reason != "stop":
            raise ServiceError(
                "Модель не вернула готовое резюме. " 
                f"Причина завершения: {llm_result.finish_reason}."
            )
        
        summary = self._validate_summary(llm_result.text)

        return Summary(
            text=summary,
            model=llm_result.model,
            prompt_id=SUMMARY_PROMPT.prompt_id,
            prompt_version=SUMMARY_PROMPT.version,
            elapsed_seconds=elapsed_seconds,
            prompt_tokens=llm_result.prompt_tokens,
            completion_tokens=llm_result.completion_tokens,
            total_tokens=llm_result.total_tokens,
            response_id=llm_result.response_id,
        )
    
    @staticmethod
    def _build_messages(user_text: str) -> list[Message]:
        return [
            {
                "role": "developer",
                "content": DEVELOPER_INSTRUCTION,
            },
            {
                "role": "user",
                "content": (
                    "<customer_request>\n"
                    f"{user_text}\n"
                    "</customer_request>"
                ),
            },
        ]
    
    @staticmethod
    def _validate_summary(summary: str | None) -> str:
        if summary is None:
            raise ServiceError("Модель не вернула текст резюме.")
        
        cleaned_summary = summary.strip()
        if not cleaned_summary:
            raise ServiceError("Модель вернула пустое резюме.")
        
        return cleaned_summary
