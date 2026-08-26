from enum import StrEnum


class EventStatus(StrEnum):
    """Статусы обработки событий для склейки кликов и покупок"""

    # Покупка сохранена, но клик для нее еще не пришел
    PENDING_CLICK = "PENDING_CLICK"

    # Клик и покупка успешно склеились, данные готовы к отправке в AdVantage
    READY_TO_SEND = "READY_TO_SEND"

    # Данные успешно доставлены во внешнюю систему AdVantage
    SENT = "SENT"
