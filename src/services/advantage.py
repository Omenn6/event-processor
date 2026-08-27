import asyncio
import logging
import random

import httpx

from src.config import settings
from src.database import async_session_maker_null_pool
from src.statuses import EventStatus
from src.utils.db_manager import DBManager

logger = logging.getLogger(__name__)


async def send_to_advantage_worker() -> None:

    logger.info("Фоновый воркер AdVantage успешно запущен.")

    base_delay = 1.0
    max_delay = 300.0
    attempt = 1

    async with httpx.AsyncClient() as client:
        while True:
            try:
                async with DBManager(
                    session_factory=async_session_maker_null_pool
                ) as db:
                    pending_payments = await db.payments.get_payments_ready_to_send(
                        limit=50
                    )
                    if not pending_payments:
                        attempt = 1
                        await asyncio.sleep(5)
                        continue

                    logger.info(
                        f"Найдено {len(pending_payments)} платежей для отправки в AdVantage. Попытка {attempt}"
                    )

                    for payment in pending_payments:
                        click = await db.clicks.get_click_by_clid(payment.clid)
                        if not click:
                            logger.warning(
                                f"Клик не найден для платежа clid: {payment.clid}. Возвращаем в ожидание."
                            )
                            payment.status = EventStatus.PENDING_CLICK
                            await db.commit()
                            continue

                        headers = {
                            "Content-Type": "application/json",
                            "Authorization": f"Bearer {settings.ADVANTAGE_TOKEN}",
                        }
                        payload = {
                            "clid": click.clid,
                            "payout": float(payment.payout),
                            "click_spend": float(click.click_spend),
                            "click_ts": click.ts.isoformat(),
                            "payment_ts": payment.ts.isoformat(),
                            "payout_currency": settings.ADVANTAGE_DEFAULT_CURRENCY,
                            "click_spend_currency": settings.ADVANTAGE_DEFAULT_CURRENCY,
                        }

                        response = await client.post(
                            url=settings.ADVANTAGE_API_URL,
                            json=payload,
                            headers=headers,
                            timeout=10.0,
                        )

                        if response.status_code == 200:
                            await db.payments.mark_payment_as_sent(
                                payment.clid,
                                payment.ts,
                            )
                            await db.commit()
                            logger.info(f"Платеж {payment.clid} успешно доставлен.")
                        else:
                            raise httpx.HTTPStatusError(
                                f"Статус {response.status_code}",
                                request=response.request,
                                response=response,
                            )

                    attempt = 1
                    continue

            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                logger.error(
                    f"Ошибка интеграции с AdVantage на попытке {attempt}: {exc}"
                )
            except Exception as exc:  # noqa: BLE001
                logger.critical(f"Непредвиденная ошибка в воркере: {exc}")

            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            jittered_delay = random.uniform(0, delay)

            logger.info(f"Воркер уходит в ожидание на {jittered_delay:.2f} сек.")
            await asyncio.sleep(jittered_delay)
            attempt += 1
