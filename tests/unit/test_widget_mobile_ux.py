"""Mobile UX regressions for the generated widget script (cycle 4)."""
import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_widget_mobile_viewport_and_input_zoom_guard():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/widget/script?mall_id=demo_mall")
    assert resp.status_code == 200
    js = resp.text
    # Dynamic viewport height keeps the input row above the mobile browser bar.
    assert "100dvh" in js
    # 16px input font prevents iOS Safari auto-zoom on focus.
    assert ".fresh-input { font-size: 16px" in js or ".fresh-input {font-size: 16px" in js or "font-size: 16px; padding: 10px 14px" in js
    # Safe-area padding for notched devices.
    assert "safe-area-inset-bottom" in js
