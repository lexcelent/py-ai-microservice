from pydantic import ValidationError

# modules
from app.config import Settings
from app.llm.client import LLMClient
from app.services.chat import ChatService
from app.services.chat_history import (
    SlidingWindowHistory,
    TokenCounter,
)
from app.services.conversation_summary import (
    ConversationSummaryService,
)
from app.console import run_console


def main() -> None:

    # get envs
    try:
        settings = Settings()
    except ValidationError as error:
        print("Ошибка конфигурации:")
        for issue in error.errors():
            field = ".".join(str(part) for part in issue["loc"])
            print(f"- {field}: {issue['msg']}")
        return
    
    # build client
    client = LLMClient(settings)
    
    token_counter = TokenCounter()
    history_policy = SlidingWindowHistory(
        token_counter=token_counter,
        input_token_budget=settings.chat_input_token_budget,
    )
    summary_service = ConversationSummaryService(client)
    chat_service = ChatService(
        llm_client=client,
        history_policy=history_policy,
        summary_service=summary_service,
    )

    # ready to work
    try:
        run_console(
            service=chat_service,
            app_env=settings.app_env,
            configured_model=settings.model,
        )
    finally:
        client.close()


if __name__ == "__main__":
    main()
