import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from app.application.store_service import store_service
from app.infrastructure.database.models import StoreModel
from app.infrastructure.database.session import async_session_factory
from app.main import app

DISABLED_MARKER = "widget disabled"


async def _make_store(mall_id: str) -> None:
    async with async_session_factory() as session:
        session.add(
            StoreModel(
                id=str(uuid.uuid4()),
                mall_id=mall_id,
                store_name="분양 매장",
            )
        )
        await session.commit()


async def _delete_store(mall_id: str) -> bool:
    async with async_session_factory() as session:
        return await store_service.delete_store(session, mall_id)


async def _get_script(mall_id: str):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.get("/api/widget/script", params={"mall_id": mall_id})


@pytest.mark.asyncio
async def test_deleted_store_returns_disabled_script():
    """Recall-by-delete must hide the widget, not fall back to the demo one."""
    await _make_store("recall_gone_mall")
    assert await _delete_store("recall_gone_mall") is True

    resp = await _get_script("recall_gone_mall")

    assert resp.status_code == 200
    assert "store deleted" in resp.text
    assert DISABLED_MARKER in resp.text
    assert "fresh-widget-launcher" not in resp.text
    assert resp.headers["cache-control"] == "no-store"


@pytest.mark.asyncio
async def test_never_existing_mall_id_still_gets_default_widget():
    """Showroom/demo policy: an unknown mall_id keeps serving the default widget."""
    resp = await _get_script("brand_never_existed_mall")

    assert resp.status_code == 200
    assert DISABLED_MARKER not in resp.text
    assert "fresh-widget-launcher" in resp.text


@pytest.mark.asyncio
async def test_recreated_store_renders_again():
    """Reissuing the same mall_id clears its tombstone (showroom re-generate)."""
    await _make_store("recall_reissue_mall")
    assert await _delete_store("recall_reissue_mall") is True
    assert "fresh-widget-launcher" not in (await _get_script("recall_reissue_mall")).text

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        created = await client.post(
            "/api/stores",
            json={
                "store_name": "재발급 매장",
                "industry": "general",
                "mall_id": "recall_reissue_mall",
            },
        )
    assert created.status_code == 201

    resp = await _get_script("recall_reissue_mall")
    assert DISABLED_MARKER not in resp.text
    assert "fresh-widget-launcher" in resp.text


@pytest.mark.asyncio
async def test_suspended_store_still_hides_widget():
    """Regression: suspension keeps hiding the widget alongside deletion."""
    await _make_store("recall_suspend_mall")
    async with async_session_factory() as session:
        store = await store_service.get_store_by_mall_id(session, "recall_suspend_mall")
        store.plan_type = "suspended"
        store.is_active = False
        await session.commit()

    resp = await _get_script("recall_suspend_mall")
    assert "store suspended" in resp.text
    assert "fresh-widget-launcher" not in resp.text
