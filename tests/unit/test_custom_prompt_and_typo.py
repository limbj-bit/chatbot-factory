import pytest
from app.infrastructure.rag.engine import correct_typos, expand_query_tokens, TYPO_CORRECTIONS
from app.application.chat_service import (
    _normalize_product_query,
    _card_query_tokens,
    filter_results_for_cards,
    ChatService,
)
from app.infrastructure.rag.engine import RAGDocument, RAGSearchResult
from app.infrastructure.database.models import StoreModel


def test_typo_correction_and_expansion():
    # 1. Direct typo corrections
    assert correct_typos("골라겐 크림") == "콜라겐 크림"
    assert correct_typos("루이셆 수딩클랜저") == "루이셀 수딩클렌저"
    assert correct_typos("피디알엔 앰플") == "pdrn 앰플"
    assert correct_typos("탈기 보관법") == "딸기 보관법"
    assert correct_typos("싸이즈 문의") == "사이즈 문의"

    # 2. expand_query_tokens includes canonical tokens
    tokens = expand_query_tokens("골라겐 크림 보여줘", industry="beauty")
    assert "콜라겐" in tokens or "탄력" in tokens

    pdrn_tokens = expand_query_tokens("피디알엔 앰플", industry="beauty")
    assert "pdrn" in pdrn_tokens

    # 3. Product query normalization with typo
    normalized = _normalize_product_query("골라겐 크림 보여줘")
    assert "콜라겐" in normalized


def test_store_custom_prompt_injected_into_system_prompt():
    store = StoreModel(
        id="store_test_01",
        mall_id="test_mall",
        store_name="루이셀테스트",
        industry="beauty",
        bot_name="루이봇",
        custom_prompt="루이셀은 30년 전통 피부과 입점 전문 화장품입니다. 오후 2시 이전 주문 당일 출고.",
    )
    prompt = ChatService._build_store_system_prompt(store)
    assert "점주 특별 전달사항" in prompt
    assert "30년 전통 피부과 입점 전문 화장품" in prompt
    assert "오후 2시 이전 주문 당일 출고" in prompt


def test_card_query_tokens_corrects_typos_and_particles():
    tokens = _card_query_tokens("골라겐 크림이나 피디알엔 앰플 보여줘")
    assert "콜라겐" in tokens
    assert "크림" in tokens
    assert "pdrn" in tokens
    assert "앰플" in tokens


def test_store_entered_product_card_keeps_explicit_price():
    doc = RAGDocument(
        document_id="DOC-PROD-PRICE",
        source="product",
        product_id="DOC-PROD-PRICE",
        title="연어 PDRN 리페어 앰플 30ml",
        content="고순도 연어 DNA 유래 PDRN 앰플",
        metadata={"price": 45000, "purchase_url": "https://example.com/p", "tags": None},
    )
    cards = ChatService._build_product_cards([RAGSearchResult(document=doc, score=1.0)])
    assert len(cards) == 1
    assert cards[0].price == 45000


def test_vague_beauty_recommend_triggers_intake_gate():
    assert (
        ChatService._deterministic_intake_reply(
            "beauty", "피부에 맞는 제품 추천해줘", "피부에 맞는 제품 추천해줘"
        )
        is not None
    )
    assert (
        ChatService._deterministic_intake_reply(
            "beauty", "건성 피부이고 탄력이 고민이에요", "건성 피부이고 탄력이 고민이에요"
        )
        is None
    )


def test_comparison_and_multi_typo_query_returns_both_matching_cards():
    hits = [
        RAGSearchResult(
            document=RAGDocument(
                document_id="p1",
                source="product",
                product_id="p1",
                title="딥 콜라겐 탄력 리프팅 크림 50ml",
                content="저분자 콜라겐 크림",
                metadata={"price": 38000},
            ),
            score=1.0,
        ),
        RAGSearchResult(
            document=RAGDocument(
                document_id="p2",
                source="product",
                product_id="p2",
                title="연어 PDRN 리페어 앰플 30ml",
                content="고순도 연어 PDRN 앰플",
                metadata={"price": 45000},
            ),
            score=0.9,
        ),
    ]
    cards_comp = filter_results_for_cards("PDRN과 콜라겐 차이점이 뭐야?", hits)
    assert {c.document.document_id for c in cards_comp} == {"p1", "p2"}

    cards_typo = filter_results_for_cards("골라겐 크림이나 피디알엔 앰플 보여줘", hits)
    assert {c.document.document_id for c in cards_typo} == {"p1", "p2"}



