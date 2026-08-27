from fastapi import APIRouter, Response, status

from src.api.dependencies import DBDep
from src.schemas.events import ClickRequest, PaymentRequest
from src.services.events import EventService

router = APIRouter(tags=["Events"])


@router.post(
    "/clicks",
    summary="Зарегистрировать клик от ADs Service",
)
async def create_click(
    click_data: ClickRequest,
    db: DBDep,
    response: Response,
):
    result = await EventService(db).process_click(click_data)
    if result is None:
        response.status_code = status.HTTP_200_OK
        return {
            "status": "ignored",
            "message": "Duplicate click artifact"
        }

    if len(result) == 0:
        response.status_code = status.HTTP_201_CREATED
        return {
            "status": "success",
            "message": "Click saved, waiting for payments"
        }

    response.status_code = status.HTTP_202_ACCEPTED
    return {
        "status": "success",
        "message": f"Click matched with {len(result)} delayed payments.",
    }


@router.post(
    "/payments",
    summary="Зарегистрировать платеж от Payment Service"
)
async def create_payment(
    payment_data: PaymentRequest,
    db: DBDep,
    response: Response,
):
    result = await EventService(db).process_payment(payment_data)

    if result == "duplicate":
        response.status_code = status.HTTP_200_OK
        return {
            "status": "ignored",
            "message": "Duplicate payment artifact"
        }

    if result:
        response.status_code = status.HTTP_202_ACCEPTED
        return {
            "status": "success",
            "message": "Payment matched with click. Sending to AdVantage.",
        }

    response.status_code = status.HTTP_201_CREATED
    return {
        "status": "success",
        "message": "Payment processed. Waiting for delayed click.",
    }
