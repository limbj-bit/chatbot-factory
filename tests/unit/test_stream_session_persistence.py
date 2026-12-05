"""Verify SSE /api/chat/stream emits session_id and widget.py persists it."""
import json
import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.mark.asyncio
async def test_stream_emits_session_id_and_widget_persists_it():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Verify /api/chat/stream emits session_id in SSE
        async with client.stream(
            "POST",
            "/api/chat/stream",
            json={
                "mall_id": "demo_mall",
                "customer_id": "guest_sse",
                "message": "운영시간이 어떻게 되나요?",
            },
        ) as resp:
            assert resp.status_code == 200
            body = (await resp.aread()).decode("utf-8")

        events = []
        for line in body.splitlines():
            if line.startswith("data: ") and line != "data: [DONE]":
                events.append(json.loads(line[6:]))

        session_events = [e for e in events if "session_id" in e]
        assert session_events, f"Expected session_id in SSE stream, got {events}"
        sid = session_events[0]["session_id"]
        assert sid

        # 2. Second turn with same session_id preserves the same session_id
        async with client.stream(
            "POST",
            "/api/chat/stream",
            json={
                "session_id": sid,
                "mall_id": "demo_mall",
                "customer_id": "guest_sse",
                "message": "배송비는 얼마인가요?",
            },
        ) as resp2:
            assert resp2.status_code == 200
            body2 = (await resp2.aread()).decode("utf-8")

        events2 = [
            json.loads(line[6:])
            for line in body2.splitlines()
            if line.startswith("data: ") and line != "data: [DONE]"
        ]
        assert any(e.get("session_id") == sid for e in events2)

        # 3. Verify /api/widget/script?mall_id=demo_mall persists data.session_id and uses markdown bold for claim result
        wresp = await client.get("/api/widget/script?mall_id=demo_mall")
        assert wresp.status_code == 200
        js = wresp.text
        assert "if (data.session_id)" in js
        assert 'localStorage.setItem("claim_chat_session_" + config.mallId, sessionId)' in js
        assert "**[진단 결과:" in js
        assert "<b>[진단 결과:" not in js
