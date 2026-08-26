from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Enum, Float, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.database import Base
from src.statuses import EventStatus


class ClicksOrm(Base):
    __tablename__ = "clicks"

    clid: Mapped[str] = mapped_column(String(255), primary_key=True)
    ad_id: Mapped[int] = mapped_column()
    click_spend: Mapped[float] = mapped_column(Float)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint("click_spend >= 0", name="check_click_spend_non_negative"),
    )


class PaymentsOrm(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    clid: Mapped[str] = mapped_column(String(255), index=True)
    payout: Mapped[float] = mapped_column(Float)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[EventStatus] = mapped_column(
        Enum(EventStatus, native_enum=False, length=30),
        default=EventStatus.PENDING_CLICK,
    )

    __table_args__ = (
        UniqueConstraint("clid", "ts", name="uq_payment_clid_ts"),
        CheckConstraint("payout >= 0", name="check_payout_non_negative"),
    )
