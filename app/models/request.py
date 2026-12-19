from enum import StrEnum

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class Category(StrEnum):
    TECHNICAL_ISSUE = "technical_issue"
    DELIVERY_PROBLEM = "delivery_problem"
    RETURN_REQUEST = "return_request"
    PAYMENT_PROBLEM = "payment_problem"
    OTHER = "other"


class Urgency(StrEnum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class MissingField(StrEnum):
    ORDER_ID = "order_id"
    PRODUCT = "product"
    PROBLEM_DESCRIPTION = "problem_description"


class RequestAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Category
    order_id: str | None = Field(description="Номер заказа. null, если не указан.")
    product: str | None = Field(description="Название товара. null если не указано.")
    urgency: Urgency
    missing_fields: list[MissingField] = Field(
        description="Сведения, которых не хватает для обработки обращения."
    )

    @field_validator("order_id")
    @classmethod
    def validate_order_id(cls, value: str | None) -> str | None:
        if value is None:
            return None
        
        value = value.strip()
        if not value:
            raise ValueError("Номер заказа не должен быть пустой строкой.")
        
        if not value.isdigit():
            raise ValueError("Номер заказа должен содержать только цифры.")
        
        return value
    
    @field_validator("missing_fields")
    @classmethod
    def validate_missing_fields(cls, value: list[MissingField]) -> list[MissingField]:
        if len(value) != len(set(value)):
            raise ValueError(
                "Список missing_fields не должен содержать повторы."
            )
        
        return value
