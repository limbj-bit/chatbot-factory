import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.application.chat_service import ChatService
from app.application.store_service import store_service
from app.core.security import rate_limiter
from app.infrastructure.database.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse, ProductRecommendationCard

router = APIRouter(prefix="/api/chat", tags=["Chat"])
chat_service = ChatService()


@router.post("", response_model=ChatResponse, dependencies=[Depends(rate_limiter(60, 60))])
async def chat_endpoint(request: ChatRequest, http_request: Request, session: AsyncSession = Depends(get_db)):
    """Synchronous chat endpoint with FAQ, Multi-tenant RAG, AI Counselor product cards, and Daily Quota gating."""
    store = await store_service.get_store_by_mall_id(session, request.mall_id)
    origin = http_request.headers.get("origin") or http_request.headers.get("referer")
    if origin and not store_service.is_domain_allowed(store, origin):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Origin not allowed")
    session_id, response_text, intent, recommended_products = await chat_service.handle_message(
        session_db=session,
        session_id=request.session_id,
        customer_id=request.customer_id,
        message_text=request.message,
        mall_id=request.mall_id,
    )
    return ChatResponse(
        session_id=session_id,
        message=response_text,
        intent=intent,
        recommended_products=recommended_products,
    )


@router.post("/stream", dependencies=[Depends(rate_limiter(60, 60))])
async def chat_stream_endpoint(request: ChatRequest, http_request: Request, session: AsyncSession = Depends(get_db)):
    store = await store_service.get_store_by_mall_id(session, request.mall_id)
    origin = http_request.headers.get("origin") or http_request.headers.get("referer")
    if origin and not store_service.is_domain_allowed(store, origin):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Origin not allowed")
    """SSE streaming chat endpoint.

    Product cards are decided INSIDE stream_chat_response (the same
    intake-gating logic as handle_message) — never by an independent RAG
    search here, otherwise vague first messages would still trigger
    premature recommendations.
    """

    async def sse_event_generator():
        cards: List[ProductRecommendationCard] = []
        session_holder: List[str] = []
        session_emitted = False
        try:
            async for item in chat_service.stream_chat_response(
                session_db=session,
                session_id=request.session_id,
                customer_id=request.customer_id,
                message_text=request.message,
                mall_id=request.mall_id,
                cards_out=cards,
                session_out=session_holder,
            ):
                if not session_emitted and session_holder:
                    session_emitted = True
                    yield f"data: {json.dumps({'session_id': session_holder[0]}, ensure_ascii=False)}\n\n"
                # Guardrail may send a full-message replace after streaming tokens.
                if isinstance(item, dict) and "__stream_replace__" in item:
                    payload = json.dumps(
                        {"replace": item["__stream_replace__"]}, ensure_ascii=False
                    )
                else:
                    payload = json.dumps({"token": item}, ensure_ascii=False)
                yield f"data: {payload}\n\n"

            if cards:
                cards_payload = json.dumps(
                    {"recommended_products": [c.model_dump() for c in cards]},
                    ensure_ascii=False,
                )
                yield f"data: {cards_payload}\n\n"
        except Exception as e:
            err_payload = json.dumps({"error": str(e)}, ensure_ascii=False)
            yield f"data: {err_payload}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        sse_event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
