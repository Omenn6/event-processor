from typing import Literal

from src.models.events import ClicksOrm, PaymentsOrm
from src.schemas.events import ClickRequest, PaymentRequest
from src.statuses import EventStatus
from src.utils.db_manager import DBManager


class EventService:
    def __init__(self, db: DBManager | None = None) -> None:
        self.db = db

    async def process_click(self, click_data: ClickRequest) -> list[PaymentsOrm] | None:
        is_new_click = await self.db.clicks.add_click_if_not_exists(click_data)
        if not is_new_click:
            return None

        pending_payments = await self.db.payments.get_pending_payments(click_data.clid)

        if pending_payments:
            for payment in pending_payments:
                payment.status = EventStatus.READY_TO_SEND

        await self.db.commit()
        return pending_payments

    async def process_payment(self, payment_data: PaymentRequest) -> ClicksOrm | Literal["duplicate"] | None:
        is_new_payment = await self.db.payments.add_payment_if_not_exists(payment_data)
        if not is_new_payment:
            return "duplicate"

        current_payment = await self.db.payments.get_payment_by_clid_and_ts(
            payment_data.clid, payment_data.ts
        )

        associated_click = await self.db.clicks.get_click_by_clid(payment_data.clid)

        if associated_click:
            current_payment.status = EventStatus.READY_TO_SEND

        await self.db.commit()
        return associated_click
