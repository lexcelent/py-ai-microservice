from dataclasses import dataclass

import openai
from openai import OpenAI

from app.config import Settings
from app.llm.errors import (
    LLMAccessError,
    LLMBalanceError,
    LLMConnectionError,
    LLMProviderError,
    LLMRateLimitError,
    LLMRequestError,
    LLMTimeoutError,
)


Message = dict[str, str]


@dataclass(frozen=True)
class LLMResult:
    text: str | None
    model: str
    finish_reason: str | None
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    response_id: str


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = OpenAI(
            base_url=str(settings.base_url),
            api_key=settings.llm_api_key.get_secret_value(),
            timeout=settings.request_timeout,
            max_retries=settings.max_retries,
        )

    def generate(self, messages: list[Message]) -> LLMResult:
        try:
            return self._generate(messages)
        except openai.AuthenticationError as err:
            raise LLMAccessError("Провайдер отклонил API-ключ.", request_id=err.request_id) from err
        except openai.PermissionDeniedError as err:
            raise LLMAccessError("Недостаточно прав для обращения к модели.", request_id=err.request_id) from err
        except (openai.BadRequestError, openai.NotFoundError, openai.UnprocessableEntityError) as err:
            raise LLMRequestError("Провайдер отклонил модель или параметры запроса.", request_id=err.request_id) from err
        except openai.RateLimitError as err:
            raise LLMRateLimitError("Достигнуто ограничение частоты или квоты.", request_id=err.request_id) from err
        except openai.APITimeoutError as err:
            raise LLMTimeoutError("Провайдер не ответил за отведенное время.") from err
        except openai.APIConnectionError as err:
            raise LLMConnectionError("Не удалось соединиться с провайдером") from err
        except openai.APIResponseValidationError as err:
            raise LLMProviderError("Провайдер вернул ответ неожиданного формата.") from err
        except openai.APIStatusError as err:
            if err.status_code == 402:
                raise LLMBalanceError("Недостаточно средств на балансе.", request_id=err.request_id) from err
            raise LLMProviderError(f"Провайдер вернул HTTP {err.status_code}.", request_id=err.request_id) from err
        except openai.APIError as err:
            raise LLMProviderError("Неизвестная ошибка провайдера") from err
    
    def _generate(self, messages: list[Message]) -> LLMResult:
        response = self._client.chat.completions.create(
            model=self._settings.model,
            messages=messages,
            temperature=self._settings.temperature,
            max_completion_tokens=self._settings.max_output_tokens,
        )

        if not response.choices:
            raise LLMProviderError("Провайдер вернул ответ без вариантов продолжения.")

        choice = response.choices[0]
        usage = response.usage

        res = LLMResult(
            text=choice.message.content,
            model=response.model,
            finish_reason=choice.finish_reason,
            prompt_tokens=usage.prompt_tokens if usage is not None else None,
            completion_tokens=usage.completion_tokens if usage is not None else None,
            total_tokens=usage.total_tokens if usage is not None else None,
            response_id=response.id,
        )

        return res
    
    def close(self) -> None:
        self._client.close()
    
