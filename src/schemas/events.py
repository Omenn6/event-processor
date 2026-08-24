from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class BaseApiModel(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )


class ClickRequest(BaseApiModel):
    clid: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
    ad_id: int = Field(ge=1)
    click_spend: float= Field(ge=0.0)
    ts: datetime


class PaymentRequest(BaseApiModel):
    clid: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
    payout: float= Field(ge=0.0)
    ts: datetime


class AdVantageRequest(BaseApiModel):
    clid: Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
    payout: float= Field(ge=0.0)
    click_spend: float= Field(ge=0.0)
    click_ts: datetime
    payment_ts: datetime
    payout_currency: str = "RUB"
    click_spend_currency: str = "RUB"
