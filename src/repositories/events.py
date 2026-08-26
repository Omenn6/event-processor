from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.events import ClicksOrm, PaymentsOrm
from src.schemas.events import ClickRequest, PaymentRequest
from src.statuses import EventStatus


class BaseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session


class ClicksRepository(BaseRepository):
    async def add_click_if_not_exists(self, data: ClickRequest) -> bool:
        add_click_stmt = (
            insert(ClicksOrm)
            .values(
                clid=data.clid,
                ad_id=data.ad_id,
                click_spend=data.click_spend,
                ts=data.ts,
            )
            .on_conflict_do_nothing(index_elements=["clid"])
        )
        result = await self.session.execute(add_click_stmt)
        return result.rowcount > 0

    async def get_click_by_clid(self, clid: str) -> ClicksOrm | None:
        query = select(ClicksOrm).where(ClicksOrm.clid == clid)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()


class PaymentsRepository(BaseRepository):
    async def add_payment_if_not_exists(self, data: PaymentRequest) -> bool:
        add_payment_stmt = (
            insert(PaymentsOrm)
            .values(clid=data.clid, payout=data.payout, ts=data.ts)
            .on_conflict_do_nothing(index_elements=["clid", "ts"])
        )
        result = await self.session.execute(add_payment_stmt)
        return result.rowcount > 0

    async def get_pending_payments(self, clid: str) -> list[PaymentsOrm]:
        query = (
            select(PaymentsOrm)
            .where(PaymentsOrm.clid == clid, PaymentsOrm.status == EventStatus.PENDING_CLICK)
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_payment_by_clid_and_ts(
        self, clid: str, ts: datetime
    ) -> PaymentsOrm | None:
        query = (
            select(PaymentsOrm)
            .where(PaymentsOrm.clid == clid, PaymentsOrm.ts == ts)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def mark_payment_as_sent(self, clid: str, ts: datetime) -> None:
        update_payment_stmt = (
            update(PaymentsOrm)
            .where(PaymentsOrm.clid == clid, PaymentsOrm.ts == ts)
            .values(status=EventStatus.SENT)
        )
        await self.session.execute(update_payment_stmt)

    async def get_payments_ready_to_send(self, limit: int = 50):
        query = (
            select(PaymentsOrm)
            .where(PaymentsOrm.status == EventStatus.READY_TO_SEND)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()
