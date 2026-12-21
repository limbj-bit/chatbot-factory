from datetime import datetime, timedelta, timezone
import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from app.infrastructure.database.models import StoreModel
from app.infrastructure.database.session import async_session_factory
from app.main import app

DISABLED_MARKER = "store suspended — widget disabled"


async def _make_store(mall_id: str, **kwargs) -> None:
    async with async_session_factory() as session:
        session.add(
            StoreModel(
                id=str(uuid.uuid4()),
                mall_id=mall_id,
                store_name="테스트매장",
                **kwargs,
            )
        )
        await session.commit()


async def _get_script(mall_id: str):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.get("/api/widget/script", params={"mall_id": mall_id})


@pytest.mark.asyncio
async def test_suspended_store_returns_disabled_script():
    await _make_store("recall_suspended_mall", plan_type="suspended")
    resp = await _get_script("recall_suspended_mall")

    assert resp.status_code == 200
    assert DISABLED_MARKER in resp.text
    # No launcher/chat window code ships at all.
    assert "fresh-widget-launcher" not in resp.text
    assert resp.headers["cache-control"] == "no-store"


@pytest.mark.asyncio
async def test_inactive_store_returns_disabled_script():
    await _make_store("recall_inactive_mall", is_active=False)
    resp = await _get_script("recall_inactive_mall")

    assert resp.status_code == 200
    assert DISABLED_MARKER in resp.text
    assert "fresh-widget-launcher" not in resp.text


@pytest.mark.asyncio
async def test_active_store_still_serves_full_widget():
    await _make_store("recall_active_mall")
    resp = await _get_script("recall_active_mall")

    assert resp.status_code == 200
    assert DISABLED_MARKER not in resp.text
    assert "fresh-widget-launcher" in resp.text


@pytest.mark.asyncio
async def test_expired_trial_keeps_banner_instead_of_hiding():
    """Trial expiry is NOT a recall: the widget stays visible with its banner."""
    await _make_store(
        "recall_expired_mall",
        plan_type="free_trial",
        expires_at=datetime.now(timezone.utc) - timedelta(days=1),
    )
    resp = await _get_script("recall_expired_mall")

    assert resp.status_code == 200
    assert DISABLED_MARKER not in resp.text
    assert "fresh-widget-launcher" in resp.text
