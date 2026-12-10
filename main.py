from time import perf_counter
from typing import Any

from pydantic import ValidationError

# modules
from app.config import Settings
from app.llm.client import LLMClient
from app.service import Service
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
    service = Service(client)

    # ready to work
    try:
        run_console(
            service=service,
            app_env=settings.app_env,
            configured_model=settings.model,
        )
    finally:
        client.close()


if __name__ == "__main__":
    main()
