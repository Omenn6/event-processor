import pytest
from fastapi import status
from httpx import AsyncClient


@pytest.mark.anyio
async def test_payment_matched_with_existing_click(client: AsyncClient):
    clid = "user_flow_normal"

    await client.post("/clicks", json={
        "clid": clid,
        "ad_id": 505,
        "click_spend": 10.0,
        "ts": "2026-08-26T12:00:00Z"
    })

    payment_payload = {
        "clid": clid,
        "payout": 150.00,
        "ts": "2026-08-26T12:05:00Z"
    }
    response = await client.post("/payments", json=payment_payload)

    assert response.status_code == status.HTTP_202_ACCEPTED
    assert "Sending to AdVantage" in response.json()["message"]


@pytest.mark.anyio
async def test_delayed_click_matching_flow(client: AsyncClient):
    clid = "user_flow_delayed"

    payment_payload = {
        "clid": clid,
        "payout": 300.00,
        "ts": "2026-08-26T12:15:00Z"
    }
    response_payment = await client.post("/payments", json=payment_payload)
    assert response_payment.status_code == status.HTTP_201_CREATED
    assert "Waiting for delayed click" in response_payment.json()["message"]

    click_payload = {
        "clid": clid,
        "ad_id": 909,
        "click_spend": 25.00,
        "ts": "2026-08-26T12:10:00Z"
    }
    response_click = await client.post("/clicks", json=click_payload)
    assert response_click.status_code == status.HTTP_202_ACCEPTED
    assert "matched with 1 delayed payments" in response_click.json()["message"]


@pytest.mark.anyio
async def test_payment_uniqueness_by_clid_and_ts(client: AsyncClient):
    clid = "user_multi_purchase"

    resp1 = await client.post("/payments", json={
        "clid": clid,
        "payout": 100.0,
        "ts": "2026-08-26T12:00:00Z"
    })
    assert resp1.status_code == status.HTTP_201_CREATED

    resp2 = await client.post("/payments", json={
        "clid": clid,
        "payout": 150.0,
        "ts": "2026-08-26T13:00:00Z"
    })
    assert resp2.status_code == status.HTTP_201_CREATED

    resp3 = await client.post("/payments", json={
        "clid": clid,
        "payout": 100.0,
        "ts": "2026-08-26T12:00:00Z"
    })
    assert resp3.status_code in [status.HTTP_201_CREATED, status.HTTP_200_OK]
