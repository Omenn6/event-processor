import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.anyio
async def test_create_click_success(client: AsyncClient):
    payload = {
        "clid": "click_success",
        "ad_id": 1,
        "click_spend": 12.50,
        "ts": "2026-08-26T12:00:00Z"
    }
    response = await client.post("/clicks", json=payload)

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["status"] == "success"


@pytest.mark.anyio
async def test_duplicate_clicks_are_ignored(client: AsyncClient):
    payload = {
        "clid": "duplicate_click",
        "ad_id": 2,
        "click_spend": 5.0,
        "ts": "2026-08-26T12:00:00Z"
    }

    response1 = await client.post("/clicks", json=payload)
    assert response1.status_code == status.HTTP_201_CREATED

    response2 = await client.post("/clicks", json=payload)
    assert response2.status_code == status.HTTP_200_OK
    assert response2.json()["status"] == "ignored"
    assert "Duplicate click artifact" in response2.json()["message"]
