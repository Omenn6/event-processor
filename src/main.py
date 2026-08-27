import asyncio
import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from src.api.events import router as events_router
from src.services.advantage import send_to_advantage_worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    worker_task = None

    if "pytest" not in sys.modules:
        worker_task = asyncio.create_task(send_to_advantage_worker())

    yield

    if worker_task is not None:
        worker_task.cancel()
        try:
            await worker_task
        except asyncio.CancelledError:
            pass


tags_metadata = [
    {
        "name": "Events",
        "description": "Эндпоинты для сбора и валидации сырых событий от внешних сервисов (ADs и Payment).",
    },
]

app = FastAPI(
    lifespan=lifespan,
    title="Event Processor API",
    description="Микросервис для надежного объединения данных о кликах и оплатах без дубликатов с гарантированной отправкой в AdVantage.",
    version="1.0.0",
    openapi_tags=tags_metadata,
)

app.include_router(events_router)

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
