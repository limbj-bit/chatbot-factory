import json
from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.application.commerce_service import commerce_service
from app.application.store_service import INDUSTRY_DEFAULTS, store_service
from app.core.security import check_rate_limit
from app.infrastructure.database.session import get_db

router = APIRouter(prefix="/api/widget", tags=["Widget"])


# 18 Luxury Commercial-Grade Vector & Portrait Badges (Bright, Minimal, Real Photo Portrait & Brand Signatures)
FLATICON_PRESET_SVGS: Dict[str, str] = {
    # 1. K-뷰티 실사 모델 카운슬러 (사장님 업로드 뷰티 화보 모델 아바타)
    "preset_beauty_model": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <clipPath id="clip_bm"><circle cx="32" cy="32" r="29.5"/></clipPath>
        <linearGradient id="ring_bm" x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
          <stop stop-color="#F9A8D4"/><stop offset="0.5" stop-color="#EC4899"/><stop offset="1" stop-color="#F43F5E"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="31" fill="url(#ring_bm)"/>
      <image href="/static/presets/beauty_model.png" x="2" y="2" width="60" height="60" preserveAspectRatio="xMidYMin slice" clip-path="url(#clip_bm)"/>
    </svg>""",
    # 2. 세이지 그린 지식백과 & 아이디어 전구 (사장님 업로드 원료/지식 일러스트)
    "preset_sage_book": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <clipPath id="clip_sb"><circle cx="32" cy="32" r="30"/></clipPath>
      </defs>
      <circle cx="32" cy="32" r="31" fill="#A3B19B"/>
      <image href="/static/presets/sage_book_bulb.jpg" x="1" y="1" width="62" height="62" preserveAspectRatio="xMidYMid slice" clip-path="url(#clip_sb)"/>
    </svg>""",
    # 3. 모던 에메랄드 미니멀 톡 (사장님 첨부 레퍼런스: 깔끔한 그린 원형 + 화이트 라인 말풍선)
    "flaticon_bubble_bot": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_emerald" x1="10" y1="6" x2="54" y2="58" gradientUnits="userSpaceOnUse">
          <stop stop-color="#34A853"/><stop offset="1" stop-color="#1E7E34"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_emerald)"/>
      <path d="M20 22H44C45.6569 22 47 23.3431 47 25V37C47 38.6569 45.6569 40 44 40H27L20 45.5V40C18.8954 40 18 39.1046 18 38V25C18 23.3431 19.3431 22 20 22Z" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    # 2. 코스봇 시그니처 로봇 (밝은 스카이블루 & 화이트 3D 글래스 로봇)
    "flaticon_cute_robot": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_cosbot" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#0284C7"/><stop offset="1" stop-color="#1E3A8A"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_cosbot)"/>
      <line x1="32" y1="12" x2="32" y2="18" stroke="#BAE6FD" stroke-width="2.8" stroke-linecap="round"/>
      <circle cx="32" cy="11" r="3.2" fill="#38BDF8"/>
      <rect x="17" y="18" width="30" height="26" rx="11" fill="#FFFFFF"/>
      <rect x="21" y="23" width="22" height="13" rx="6" fill="#0F172A"/>
      <circle cx="27.5" cy="29.5" r="2.3" fill="#38BDF8"/><circle cx="36.5" cy="29.5" r="2.3" fill="#38BDF8"/>
      <path d="M28.5 39C30 40.3 34 40.3 35.5 39" stroke="#0284C7" stroke-width="2.2" stroke-linecap="round"/>
    </svg>""",
    # 3. 브라이트 오로라 AI 스파클 (Apple Intelligence 감성 화이트&라벤더 오로라)
    "flaticon_smart_ai": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_aurora" x1="6" y1="6" x2="58" y2="58" gradientUnits="userSpaceOnUse">
          <stop stop-color="#EEF2FF"/><stop offset="0.5" stop-color="#FCE7F3"/><stop offset="1" stop-color="#E0F2FE"/>
        </linearGradient>
        <linearGradient id="star_grad" x1="16" y1="16" x2="48" y2="48" gradientUnits="userSpaceOnUse">
          <stop stop-color="#6366F1"/><stop offset="0.5" stop-color="#EC4899"/><stop offset="1" stop-color="#06B6D4"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_aurora)" stroke="#E2E8F0" stroke-width="1.5"/>
      <path d="M31 14C31.8 23.2 34.8 26.2 44 27C34.8 27.8 31.8 30.8 31 40C30.2 30.8 27.2 27.8 18 27C27.2 26.2 30.2 23.2 31 14Z" fill="url(#star_grad)"/>
      <path d="M45 36C45.4 40.2 46.8 41.6 51 42C46.8 42.4 45.4 43.8 45 48C44.6 43.8 43.2 42.4 39 42C43.2 41.6 44.6 40.2 45 36Z" fill="#EC4899"/>
    </svg>""",
    # 4. 채널톡 스타일 브라이트 스마일톡 (선명한 로얄블루 + 화이트 스마일 버블)
    "flaticon_yellow_talk": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_ch" x1="10" y1="8" x2="54" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#4F46E5"/><stop offset="1" stop-color="#2563EB"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_ch)"/>
      <path d="M18 30.5C18 22.5 24.3 16.5 32.5 16.5C40.7 16.5 47 22.5 47 30.5C47 38.5 40.7 44.5 32.5 44.5C29.8 44.5 27.3 43.8 25.1 42.6L18.5 45.5L20.1 39.2C18.8 36.7 18 33.7 18 30.5Z" fill="#FFFFFF"/>
      <circle cx="27.5" cy="29" r="2.2" fill="#2563EB"/><circle cx="37.5" cy="29" r="2.2" fill="#2563EB"/>
      <path d="M27.5 34.2C29.5 36.8 35.5 36.8 37.5 34.2" stroke="#2563EB" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",
    # 5. 로즈골드 뷰티 컨시어지 (화사한 핑크 코랄 + 세련된 부티크 보틀 라인아트)
    "flaticon_beauty_fairy": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_rose" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#FFF1F2"/><stop offset="1" stop-color="#FCE7F3"/>
        </linearGradient>
        <linearGradient id="fg_rose" x1="20" y1="16" x2="44" y2="48" gradientUnits="userSpaceOnUse">
          <stop stop-color="#F43F5E"/><stop offset="1" stop-color="#DB2777"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_rose)" stroke="#FBCFE8" stroke-width="1.5"/>
      <rect x="28" y="15" width="8" height="5" rx="2" fill="url(#fg_rose)"/>
      <path d="M26 22H38L41 27V44C41 46.2 39.2 48 37 48H27C24.8 48 23 46.2 23 44V27L26 22Z" fill="#FFFFFF" stroke="url(#fg_rose)" stroke-width="2.6" stroke-linejoin="round"/>
      <circle cx="32" cy="35" r="4.5" stroke="url(#fg_rose)" stroke-width="2"/>
      <path d="M46 16L47 19L50 20L47 21L46 24L45 21L42 20L45 19L46 16Z" fill="#F43F5E"/>
    </svg>""",
    # 6. 클린 화이트 헤드셋 컨시어지 (밝은 스카이화이트 + 모던 블루 헤드셋 아이콘)
    "flaticon_cs_agent": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_sky" x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#F0F9FF"/><stop offset="1" stop-color="#DBEAFE"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_sky)" stroke="#BFDBFE" stroke-width="1.5"/>
      <path d="M19 32V29C19 21.8203 24.8203 16 32 16C39.1797 16 45 21.8203 45 29V32" stroke="#0284C7" stroke-width="3.2" stroke-linecap="round"/>
      <rect x="16" y="29" width="6" height="11" rx="3" fill="#0284C7"/>
      <rect x="42" y="29" width="6" height="11" rx="3" fill="#0284C7"/>
      <path d="M45 38C45 42.5 40.5 46 34 46H30" stroke="#0284C7" stroke-width="2.8" stroke-linecap="round"/>
      <circle cx="30" cy="46" r="2.5" fill="#0284C7"/>
    </svg>""",
    # 7. 티파니 민트 더마 클리닉 (화사한 민트 배경 + 에메랄드 더마 실드 & 크로스)
    "flaticon_derma_doctor": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.5"/>
      <path d="M32 15L46 20.5V31C46 40.5 39.8 47.5 32 50.5C24.2 47.5 18 40.5 18 31V20.5L32 15Z" fill="#FFFFFF" stroke="#059669" stroke-width="2.6" stroke-linejoin="round"/>
      <path d="M32 25V37M26 31H38" stroke="#10B981" stroke-width="3.2" stroke-linecap="round"/>
    </svg>""",
    # 8. 바이오 랩 글래스 플라스크 (아이스블루 배경 + 미니멀 연구 플라스크)
    "flaticon_lab_flask": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#F0FDFA" stroke="#99F6E4" stroke-width="1.5"/>
      <path d="M27 17H37M29.5 17V26L20.5 41.5C19.5 43.2 20.7 45.5 22.8 45.5H41.2C43.3 45.5 44.5 43.2 43.5 41.5L34.5 26V17" stroke="#0D9488" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M23 37.5H41L43 41.2C43.8 42.6 42.8 44 41.2 44H22.8C21.2 44 20.2 42.6 21 41.2L23 37.5Z" fill="#14B8A6"/>
      <circle cx="30" cy="32" r="1.8" fill="#14B8A6"/><circle cx="34.5" cy="29" r="1.4" fill="#14B8A6"/>
    </svg>""",
    # 9. 아쿠아 수분 세럼 드롭 (투명감 있는 아쿠아 블루 그라데이션 + 화이트 물방울)
    "flaticon_serum_drop": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_aqua" x1="12" y1="8" x2="52" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#38BDF8"/><stop offset="1" stop-color="#0284C7"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_aqua)"/>
      <path d="M32 15C32 15 19 29.5 19 38.5C19 45.6797 24.8203 51.5 32 51.5C39.1797 51.5 45 45.6797 45 38.5C45 29.5 32 15 32 15Z" fill="#FFFFFF"/>
      <path d="M25.5 36.5C25.5 39.8 27.8 42.5 31 43.2" stroke="#0284C7" stroke-width="2.5" stroke-linecap="round"/>
    </svg>""",
    # 10. 샴페인 골드 VIP 크라운 (크림 아이보리 배경 + 럭셔리 골드 라인 크라운)
    "flaticon_luxury_crown": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#FFFBEB" stroke="#FDE68A" stroke-width="1.5"/>
      <path d="M17 42L20.5 24L28 31.5L32 20L36 31.5L43.5 24L47 42H17Z" fill="#FEF3C7" stroke="#D97706" stroke-width="2.6" stroke-linejoin="round"/>
      <line x1="18" y1="46" x2="46" y2="46" stroke="#D97706" stroke-width="2.8" stroke-linecap="round"/>
      <circle cx="32" cy="17.5" r="2.2" fill="#D97706"/><circle cx="19.5" cy="21" r="1.8" fill="#D97706"/><circle cx="44.5" cy="21" r="1.8" fill="#D97706"/>
    </svg>""",
    # 11. 인터콤 스타일 듀얼 버블 (세련된 바이올렛 퍼플 + 겹침 말풍선)
    "flaticon_cyber_bot": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_violet" x1="10" y1="8" x2="54" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#8B5CF6"/><stop offset="1" stop-color="#6D28D9"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_violet)"/>
      <rect x="16" y="18" width="24" height="18" rx="6" fill="#DDD6FE" fill-opacity="0.45"/>
      <path d="M23 25H44C46.2091 25 48 26.7909 48 29V39C48 41.2091 46.2091 43 44 43H31L24 47.5V43H23C20.7909 43 19 41.2091 19 39V29C19 26.7909 20.7909 25 23 25Z" fill="#FFFFFF"/>
      <line x1="26" y1="32" x2="41" y2="32" stroke="#6D28D9" stroke-width="2.6" stroke-linecap="round"/>
      <line x1="26" y1="36.5" x2="36" y2="36.5" stroke="#6D28D9" stroke-width="2.6" stroke-linecap="round"/>
    </svg>""",
    # 12. 파스텔 코랄 하트 케어 (따뜻한 피치핑크 + 하트 말풍선 아이콘)
    "flaticon_cute_puppy": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#FFF1F2" stroke="#FECDD3" stroke-width="1.5"/>
      <path d="M32 45.5C32 45.5 17 36.2 17 26.2C17 21.4 20.8 17.8 25.3 17.8C28.2 17.8 30.7 19.3 32 21.6C33.3 19.3 35.8 17.8 38.7 17.8C43.2 17.8 47 21.4 47 26.2C47 36.2 32 45.5 32 45.5Z" fill="#FB7185" stroke="#E11D48" stroke-width="2" stroke-linejoin="round"/>
      <path d="M23.5 24C22.2 25.2 21.8 27 22.2 28.5" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>
    </svg>""",
    # 13. 호텔 컨시어지 골드 벨 (밝은 웜그레이 + 프리미엄 컨시어지 데스크 벨)
    "flaticon_cat_butler": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="1.5"/>
      <path d="M29 18H35M32 18V21" stroke="#0F172A" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M19 39C19 31.8203 24.8203 26 32 26C39.1797 26 45 31.8203 45 39H19Z" fill="#FBBF24" stroke="#0F172A" stroke-width="2.6" stroke-linejoin="round"/>
      <line x1="16" y1="43" x2="48" y2="43" stroke="#0F172A" stroke-width="3" stroke-linecap="round"/>
    </svg>""",
    # 14. 부티크 쇼퍼백 컨시어지 (화사한 핑크 화이트 + 미니멀 브랜드 쇼퍼백)
    "flaticon_shopping_bag": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#FDF2F8" stroke="#FBCFE8" stroke-width="1.5"/>
      <rect x="19" y="24" width="26" height="23" rx="4" fill="#FFFFFF" stroke="#DB2777" stroke-width="2.6"/>
      <path d="M26 26V21C26 17.6863 28.6863 15 32 15C35.3137 15 38 17.6863 38 21V26" stroke="#DB2777" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M28 35.5L31 38.5L37 32.5" stroke="#EC4899" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    # 15. 오가닉 보태니컬 리프 (밝은 프레시 그린 + 자연주의 보태니컬 잎사귀)
    "flaticon_fresh_leaf": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="1.5"/>
      <path d="M21 43C21 29 31 19 45 19C45 33 35 43 21 43Z" fill="#DCFCE7" stroke="#16A34A" stroke-width="2.6" stroke-linejoin="round"/>
      <path d="M21 43L36 28" stroke="#16A34A" stroke-width="2.6" stroke-linecap="round"/>
    </svg>""",
    # 16. 트러스트 실드 A/S 보증 (선명한 코발트 블루 + 화이트 안심 체크 실드)
    "flaticon_shield_as": """<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="bg_trust" x1="10" y1="8" x2="54" y2="56" gradientUnits="userSpaceOnUse">
          <stop stop-color="#2563EB"/><stop offset="1" stop-color="#1D4ED8"/>
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#bg_trust)"/>
      <path d="M32 15L46 20.5V31C46 40.5 39.8 47.5 32 50.5C24.2 47.5 18 40.5 18 31V20.5L32 15Z" stroke="#FFFFFF" stroke-width="2.8" stroke-linejoin="round"/>
      <path d="M26.5 32.5L30.5 36.5L38.5 27.5" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
}


@router.get("/teaser-defaults")
async def get_teaser_defaults(
    industry: str = Query("general"),
    bot_name: str = Query("상담봇"),
):
    """Industry seed lines + default timings for closed-chat teaser popups."""
    from app.application.first_screen import DEFAULT_TEASER
    from app.domain.teaser_prompts import get_teaser_prompts

    return {
        "prompts": get_teaser_prompts(industry, bot_name),
        "first_delay_ms": DEFAULT_TEASER["first_delay_ms"],
        "visible_ms": DEFAULT_TEASER["visible_ms"],
        "gap_ms": DEFAULT_TEASER["gap_ms"],
        "max_shows": DEFAULT_TEASER["max_shows"],
    }


@router.get("/script")
async def get_dynamic_widget_script(
    request: Request,
    mall_id: str = Query("demo_mall", description="Store Mall ID"),
    preview_icon: str = Query("", description="Instant preview icon override"),
    preview_shape: str = Query("", description="Instant preview launcher shape override"),
    preview_template: str = Query("", description="Instant preview chat template override"),
    preview_bot_name: str = Query("", description="Instant preview bot name override"),
    preview_store_name: str = Query("", description="Instant preview store name override"),
    preview_label: str = Query("", description="Instant preview bot label override"),
    preview_badge: str = Query("", description="Instant preview brand badge override"),
    preview_industry: str = Query("", description="Instant preview industry override"),
    preview_email: str = Query("", description="Instant preview contact email override"),
    preview_hours: str = Query("", description="Instant preview business hours override"),
    preview_welcome_message: str = Query("", description="Instant preview welcome message override"),
    preview_welcome_bubbles: str = Query(
        "",
        description="Instant preview bubbles joined by |||",
    ),
    preview_bubble_first_delay_ms: int = Query(-1, description="First bubble delay ms (-1=store default)"),
    preview_bubble_gap_ms: int = Query(-1, description="Gap between bubbles ms (-1=store default)"),
    preview_teaser_prompts: str = Query("", description="Teaser prompts joined by |||"),
    preview_teaser_first_delay_ms: int = Query(-1, description="Teaser first delay ms (-1=store)"),
    preview_teaser_visible_ms: int = Query(-1, description="Teaser visible ms (-1=store)"),
    preview_teaser_gap_ms: int = Query(-1, description="Teaser gap ms (-1=store)"),
    preview_teaser_max_shows: int = Query(-1, description="Teaser max shows (-1=store)"),
    preview_quick_buttons: str = Query("", description="Instant preview comma-separated quick buttons override"),
    preview_pos: str = Query("", description="Instant preview horizontal position (bottom_right or bottom_left)"),
    preview_bottom: int = Query(0, description="Instant preview bottom offset in px"),
    preview_side: int = Query(0, description="Instant preview side offset in px"),
    preview_commerce: str = Query("", description="Instant preview commerce platform override"),
    preview_avatar_url: str = Query("", description="Instant preview custom avatar data URL / URL"),
    preview_theme_color: str = Query("", description="Instant preview theme color override"),
    preview_avatar_px: int = Query(0, description="Instant preview launcher avatar diameter in px"),
    preview_brand_logo_url: str = Query("", description="Instant preview header brand logo URL"),
    session: AsyncSession = Depends(get_db),
):
    """Serve a dynamically customized JavaScript widget with 10 Commercial Chat Window Templates & 16 Flaticon Avatars."""
    # Per-store bandwidth guard: the script is ~80KB, so bot loops against one
    # mall_id dominate outbound bandwidth. 60/min per mall_id stays far above
    # any real storefront pageview rate.
    try:
        check_rate_limit(f"widget_script:{mall_id}", limit=60, window_sec=60)
    except HTTPException:
        from app.core.logging import logger as _log

        _log.warning("[Widget] script rate-limited mall_id=%s", mall_id)
        raise
    try:
        store = await store_service.get_store_by_mall_id(session, mall_id)
    except Exception as e:
        # Preview/showroom must not die on schema drift; fall back to query overrides.
        from app.core.logging import logger as _log

        _log.exception("[Widget] store lookup failed mall_id=%s: %s", mall_id, e)
        try:
            await session.rollback()
        except Exception:
            pass
        store = None

    origin_or_referer = request.headers.get("origin") or request.headers.get("referer")
    # The widget talks back to THIS backend (Render), not the host page origin.
    backend_origin = str(request.base_url).rstrip("/")
    # Render terminates TLS upstream; force https so the widget never
    # talks to the backend over plain http (which would be blocked).
    if backend_origin.startswith("http://"):
        backend_origin = "https://" + backend_origin[len("http://"):]
    if not store_service.is_domain_allowed(store, origin_or_referer):
        blocked_js = f'console.warn("[ChatbotFactory] Unauthorized domain for mall_id={mall_id}. Allowed domains: {store.allowed_domains if store else ""}");'
        return Response(content=blocked_js, media_type="application/javascript")

    # Recalled/suspended stores must render nothing at all on the host page:
    # ship a comment-only script so no launcher, chat window or teaser is ever
    # created, even if the host re-embeds the tag later. Trial expiry is a
    # different case and keeps the existing "기간 만료 안내" banner.
    def _disabled_script(reason: str) -> Response:
        return Response(
            content=f"/* ChatbotFactory: {reason} — widget disabled. */",
            media_type="application/javascript",
            headers={"Cache-Control": "no-store"},
        )

    if store and (not store.is_active or store.plan_type == "suspended"):
        return _disabled_script("store suspended")

    # Deleted (recalled) stores have no row left, so without this tombstone
    # check they would fall back to the default demo widget below.
    if store is None and await store_service.is_store_deleted(session, mall_id):
        return _disabled_script("store deleted")

    title = preview_store_name or (store.store_name if store else "코스라프리")
    industry = preview_industry or (store.industry if store else "general")
    ind_defaults = INDUSTRY_DEFAULTS.get(industry, INDUSTRY_DEFAULTS["general"])
    if preview_theme_color.strip():
        theme_color = preview_theme_color.strip()
    elif store and store.theme_color:
        theme_color = store.theme_color
    else:
        theme_color = ind_defaults.get("theme_color", "#0284C7")
    bot_name = preview_bot_name or (store.bot_name if store and store.bot_name else ind_defaults.get("bot_name", "코스봇"))
    brand_badge = preview_badge or (store.brand_badge if store and store.brand_badge else title[:8])
    brand_logo_url = ""
    if preview_brand_logo_url.strip():
        brand_logo_url = preview_brand_logo_url.strip()
    elif store is not None:
        brand_logo_url = store_service._safe_brand_logo_url(store) or ""
    # Never ship multi-MB logos in the widget script.
    if brand_logo_url.startswith("data:") and len(brand_logo_url) > 20_000:
        from app.infrastructure.avatar_compress import (
            bytes_to_data_uri,
            compress_logo_bytes,
        )
        import base64 as _b64_logo

        try:
            _comma = brand_logo_url.find(",")
            _raw = _b64_logo.b64decode(brand_logo_url[_comma + 1 :], validate=False)
            _data, _mime = compress_logo_bytes(_raw, max_edge=96)
            brand_logo_url = bytes_to_data_uri(_data, _mime)
            if store is not None and (store.brand_logo_url or "") != brand_logo_url:
                store.brand_logo_url = brand_logo_url
                try:
                    await session.commit()
                except Exception:
                    await session.rollback()
        except Exception:
            brand_logo_url = ""
    header_title = (store.header_title if store and store.header_title else "고객상담센터")
    chat_template = preview_template or (store.chat_template if store and store.chat_template else "cosraw_grid")
    contact_email = preview_email or (store.contact_email if store and store.contact_email else ind_defaults.get("contact_email", "contact@cosrawfree.com"))
    business_hours = preview_hours or (store.business_hours if store and store.business_hours else "365일 24시간")
    input_placeholder = (
        store.input_placeholder
        if store and store.input_placeholder and not preview_industry
        else ind_defaults.get("input_placeholder", "궁금한 내용이나 질문을 입력하세요...")
    )

    quick_buttons: List[str] = []
    if preview_quick_buttons.strip():
        quick_buttons = [x.strip() for x in preview_quick_buttons.split(",") if x.strip()]
    elif store and store.quick_buttons_json and not preview_industry:
        try:
            quick_buttons = json.loads(store.quick_buttons_json)
        except Exception:
            quick_buttons = []
    if not quick_buttons:
        if industry not in INDUSTRY_DEFAULTS and industry.strip():
            custom_ind = industry.strip()
            quick_buttons = [
                f"📌 {custom_ind} 주요 안내",
                "💰 비용 / 견적 / 가격 문의",
                "📅 예약 / 신청 / 일정 확인",
                "📍 위치 / 운영시간 안내",
                "💬 담당자 연결 / 기타 문의",
            ]
        else:
            quick_buttons = ind_defaults.get("quick_buttons", [])
    if preview_welcome_message:
        welcome_msg = preview_welcome_message.replace(chr(10), "\\n")
    elif store and store.welcome_message and not preview_store_name and not preview_bot_name and not preview_industry:
        welcome_msg = store.welcome_message.replace("\n", "\\n")
    elif industry in INDUSTRY_DEFAULTS and industry != "raw_materials":
        base_welcome = ind_defaults.get("welcome_message", "")
        welcome_msg = f"안녕하세요! <b>{title}</b> AI 상담사 <b>'{bot_name}'</b>입니다. ✨\\n" + (
            base_welcome.split("\n", 1)[1] if "\n" in base_welcome else base_welcome
        )
    elif industry not in INDUSTRY_DEFAULTS and industry.strip():
        welcome_msg = f"안녕하세요! <b>{title} ({industry.strip()})</b> AI 상담사 <b>'{bot_name}'</b>입니다. ✨\\n궁금하신 서비스, 예약/견적 문의 또는 상담 내용을 편하게 말씀해 주세요!"
    else:
        welcome_msg = f"안녕하세요. {title}의 AI 상담사 <b>'{bot_name}'</b> 입니다. 🧪\\n어떤 원료나 서비스가 궁금하신가요?"

    from app.application.first_screen import read_first_screen, read_teaser, split_welcome_to_bubbles

    _policy = {}
    if store and store.policy_config_json:
        try:
            _policy = json.loads(store.policy_config_json or "{}")
        except Exception:
            _policy = {}
    _fs = read_first_screen(_policy if isinstance(_policy, dict) else {}, store.welcome_message if store else "")
    if preview_welcome_bubbles.strip():
        welcome_bubbles = [b.strip() for b in preview_welcome_bubbles.split("|||") if b.strip()]
    elif preview_welcome_message.strip():
        welcome_bubbles = split_welcome_to_bubbles(preview_welcome_message.replace("\\n", "\n"))
    else:
        welcome_bubbles = _fs["bubbles"] or split_welcome_to_bubbles(
            welcome_msg.replace("\\n", "\n").replace("<b>", "").replace("</b>", "")
        )
    if not welcome_bubbles:
        welcome_bubbles = [welcome_msg.replace("\\n", "\n")]
    bubble_first_delay_ms = (
        preview_bubble_first_delay_ms
        if preview_bubble_first_delay_ms >= 0
        else int(_fs.get("first_delay_ms") or 0)
    )
    bubble_gap_ms = (
        preview_bubble_gap_ms if preview_bubble_gap_ms >= 0 else int(_fs.get("bubble_gap_ms") or 450)
    )
    _teaser = read_teaser(
        _policy if isinstance(_policy, dict) else {},
        industry=industry,
        bot_name=bot_name,
    )
    if preview_teaser_prompts.strip():
        teaser_prompts_list = [p.strip() for p in preview_teaser_prompts.split("|||") if p.strip()]
    else:
        teaser_prompts_list = list(_teaser["prompts"])
    teaser_first_delay_ms = (
        preview_teaser_first_delay_ms
        if preview_teaser_first_delay_ms >= 0
        else int(_teaser["first_delay_ms"])
    )
    teaser_visible_ms = (
        preview_teaser_visible_ms if preview_teaser_visible_ms >= 0 else int(_teaser["visible_ms"])
    )
    teaser_gap_ms = (
        preview_teaser_gap_ms if preview_teaser_gap_ms >= 0 else int(_teaser["gap_ms"])
    )
    teaser_max_shows = (
        preview_teaser_max_shows if preview_teaser_max_shows >= 0 else int(_teaser["max_shows"])
    )

    bot_icon_style = preview_icon or (store.bot_icon_style if store and store.bot_icon_style else ind_defaults.get("bot_icon_style", "flaticon_cute_robot"))
    launcher_shape = preview_shape or (store.launcher_shape if store and store.launcher_shape else "cosbot_badge")
    bot_label = preview_label or (store.bot_label if store and store.bot_label else f"{bot_name} 상담")
    # Avatar priority: explicit preview URL → saved store avatar when the
    # showroom is not forcing a different preset-only icon.
    bot_avatar_url = ""
    if preview_avatar_url.strip():
        bot_avatar_url = preview_avatar_url.strip()
    elif store and store.bot_avatar_url:
        if (
            not preview_icon
            or preview_icon == "custom_upload"
            or preview_icon == (store.bot_icon_style or "")
        ):
            bot_avatar_url = store.bot_avatar_url

    # Legacy rows may hold multi-MB data URIs. Compress for the script and
    # persist the tiny copy so the live mall never falls back to the robot SVG.
    if bot_avatar_url.startswith("data:") and len(bot_avatar_url) > 20_000:
        from app.infrastructure.avatar_compress import compress_avatar_data_uri

        compressed = compress_avatar_data_uri(bot_avatar_url, force=True)
        if compressed:
            if (
                store is not None
                and store.bot_avatar_url
                and len(store.bot_avatar_url) > len(compressed) + 1000
            ):
                store.bot_avatar_url = compressed
                try:
                    await session.commit()
                except Exception:
                    await session.rollback()
            bot_avatar_url = compressed
        else:
            # Keep trying a tinier encode; only then drop to preset SVG.
            compressed = compress_avatar_data_uri(
                bot_avatar_url, force=True, target_px=48
            )
            bot_avatar_url = compressed or ""

    if bot_avatar_url:
        safe_url = bot_avatar_url.replace('"', '\\"')
        icon_graphic_html = f'<img src="{safe_url}" alt="bot" class="fresh-bot-avatar-img" />'
    else:
        if bot_icon_style == "preset_beauty_model":
            import base64 as _b64
            try:
                with open("static/presets/beauty_model.png", "rb") as _f:
                    _img_b64 = _b64.b64encode(_f.read()).decode("ascii")
                icon_graphic_html = '<img src="data:image/png;base64,' + _img_b64 + '" alt="bot" style="width:100%;height:100%;object-fit:cover;border-radius:50%;" />'
            except Exception:
                svg_raw = FLATICON_PRESET_SVGS.get(bot_icon_style, FLATICON_PRESET_SVGS["flaticon_cute_robot"])
                svg_single_line = " ".join(line.strip() for line in svg_raw.splitlines())
                icon_graphic_html = svg_single_line
        else:
            svg_raw = FLATICON_PRESET_SVGS.get(bot_icon_style, FLATICON_PRESET_SVGS["flaticon_cute_robot"])
            svg_single_line = " ".join(line.strip() for line in svg_raw.splitlines())
            icon_graphic_html = svg_single_line

    remaining_days = None
    is_expired = False
    expiry_warning = False
    status_message = ""
    if store:
        remaining_days, is_expired, expiry_warning, status_message = (
            store_service.evaluate_subscription_status(store)
        )

    upload_guide = ind_defaults.get("upload_guide", "📷 손상 상품 / 참고 사진 업로드 접수")

    saved_layout = {}
    saved_commerce_platform = "none"
    if store and store.policy_config_json:
        try:
            p_dict = json.loads(store.policy_config_json)
            if isinstance(p_dict, dict):
                saved_layout = p_dict.get("widget_layout", {}) or {}
                comm_info = p_dict.get("commerce_api", {}) or {}
                if isinstance(comm_info, dict) and comm_info.get("platform"):
                    saved_commerce_platform = str(comm_info.get("platform"))
        except Exception:
            saved_layout = {}

    commerce_platform = (preview_commerce or saved_commerce_platform or "none").strip()
    commerce_badge_map = {
        "coupang_wing": "🚀 쿠팡 Wing 실시간 연동",
        "coupang": "🚀 쿠팡 Wing 실시간 연동",
        "naver_smartstore": "🟢 스마트스토어 실시간 연동",
        "smartstore": "🟢 스마트스토어 실시간 연동",
        "cafe24": "🛍️ 카페24 실시간 연동",
        "imweb": "🎨 아임웹 실시간 연동",
    }
    commerce_badge = commerce_badge_map.get(commerce_platform, "📦 스토어 API 실시간 연동" if commerce_platform != "none" else "")

    # Cafe24: only show "실시간 연동" when the owner actually finished OAuth.
    # Keys saved but not yet authorized -> "연동 대기" badge.
    if commerce_platform == "cafe24" and store and not preview_commerce:
        conn = await commerce_service.get_connection(session, store.mall_id)
        if conn is None or conn.status != "connected":
            commerce_badge = "⏳ 카페24 연동 대기"

    widget_pos = preview_pos or saved_layout.get("pos", "bottom_right")
    bottom_px = preview_bottom if preview_bottom > 0 else int(saved_layout.get("bottom_px", 24))
    side_px = preview_side if preview_side > 0 else int(saved_layout.get("side_px", 24))
    bottom_px = max(10, min(260, bottom_px))
    side_px = max(10, min(220, side_px))
    try:
        raw_avatar_px = (
            preview_avatar_px
            if preview_avatar_px > 0
            else int(saved_layout.get("avatar_px", 76) or 76)
        )
    except Exception:
        raw_avatar_px = 76
    avatar_px = max(56, min(96, raw_avatar_px))
    badge_w = avatar_px + 12
    badge_h = avatar_px + 16
    mobile_avatar_px = max(52, min(84, int(round(avatar_px * 0.84))))
    mobile_badge_w = mobile_avatar_px + 12
    mobile_badge_h = mobile_avatar_px + 16
    win_bottom_px = bottom_px + avatar_px + 20
    teaser_bottom_px = bottom_px + avatar_px + 12
    teaser_side_gap = avatar_px + 6
    horiz_css = f"left: {side_px}px; right: auto;" if widget_pos == "bottom_left" else f"right: {side_px}px; left: auto;"
    # Teaser bubble sits inward from the launcher (toward page center).
    teaser_horiz_css = (
        f"left: {side_px + teaser_side_gap}px; right: auto;"
        if widget_pos == "bottom_left"
        else f"right: {side_px + teaser_side_gap}px; left: auto;"
    )
    teaser_tail_side = "left" if widget_pos == "bottom_left" else "right"

    teaser_prompts = [] if is_expired else teaser_prompts_list
    teaser_prompts_js = json.dumps(teaser_prompts, ensure_ascii=False)

    is_expired_js = "true" if is_expired else "false"
    expiry_warning_js = "true" if expiry_warning else "false"
    remaining_days_js = str(remaining_days) if remaining_days is not None else "null"
    safe_status_msg = status_message.replace('"', '\\"').replace("\n", "\\n")
    safe_label = bot_label.replace('"', '\\"')
    safe_bot_name = bot_name.replace('"', '\\"')
    safe_brand_badge = brand_badge.replace('"', '\\"')
    safe_brand_logo = (brand_logo_url or "").replace("\\", "\\\\").replace('"', '\\"')
    if brand_logo_url:
        safe_logo_src = brand_logo_url.replace('"', "&quot;")
        brand_pill_html = (
            f'<span class="fresh-brand-pill has-logo">'
            f'<img src="{safe_logo_src}" alt="{safe_brand_badge}" class="fresh-brand-logo-img" />'
            f"</span>"
        )
    else:
        brand_pill_html = f'<span class="fresh-brand-pill">{safe_brand_badge}</span>'
    safe_header_title = header_title.replace('"', '\\"')
    safe_email = contact_email.replace('"', '\\"')
    safe_hours = business_hours.replace('"', '\\"')
    safe_placeholder = input_placeholder.replace('"', '\\"')
    safe_title = title.replace("\\", "\\\\").replace('"', '\\"')
    safe_upload_guide = upload_guide.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    safe_welcome_msg = welcome_msg.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    welcome_bubbles_js = json.dumps(
        [b.replace("\n", "<br>") for b in welcome_bubbles],
        ensure_ascii=False,
    )
    safe_commerce_platform = commerce_platform.replace('"', '\\"')
    safe_commerce_badge = commerce_badge.replace('"', '\\"')
    quick_buttons_js = json.dumps(quick_buttons, ensure_ascii=False)
    presets_js = json.dumps(
        {k: " ".join(line.strip() for line in v.splitlines()).replace("/static/presets/beauty_model.png", "DATA_URI_BEAUTY").replace("/static/presets/", backend_origin + "/static/presets/") for k, v in FLATICON_PRESET_SVGS.items()},
        ensure_ascii=False,
    )

    # Embed beauty model image as base64 data URI to ensure it renders in all contexts
    import base64 as _b64_mod
    try:
        with open("static/presets/beauty_model.png", "rb") as _f:
            _img_b64 = _b64_mod.b64encode(_f.read()).decode("ascii")
            _beauty_data_uri = "data:image/png;base64," + _img_b64
    except Exception:
        _beauty_data_uri = backend_origin + "/static/presets/beauty_model.png"
    presets_js = presets_js.replace("DATA_URI_BEAUTY", _beauty_data_uri)

    js_content = f"""
(function () {{
  "use strict";

  // Remove any previous instance for live preview hot-reload
  document.querySelectorAll(".fresh-widget-launcher").forEach(el => el.remove());
  document.querySelectorAll(".fresh-widget-window").forEach(el => el.remove());
  document.querySelectorAll(".fresh-teaser-bubble").forEach(el => el.remove());

  window.CHATBOT_FACTORY_SVGS = {presets_js};

  const config = {{
    mallId: "{mall_id}",
    title: "{safe_title}",
    industry: "{industry}",
    primaryColor: "{theme_color}",
    botIconStyle: "{bot_icon_style}",
    launcherShape: "{launcher_shape}",
    botLabel: "{safe_label}",
    botName: "{safe_bot_name}",
    brandBadge: "{safe_brand_badge}",
    brandLogoUrl: "{safe_brand_logo}",
    headerTitle: "{safe_header_title}",
    chatTemplate: "{chat_template}",
    quickButtons: {quick_buttons_js},
    teaserPrompts: {teaser_prompts_js},
    teaserFirstDelayMs: {teaser_first_delay_ms},
    teaserVisibleMs: {teaser_visible_ms},
    teaserGapMs: {teaser_gap_ms},
    teaserMaxShows: {teaser_max_shows},
    contactEmail: "{safe_email}",
    businessHours: "{safe_hours}",
    inputPlaceholder: "{safe_placeholder}",
    welcomeMessage: "{safe_welcome_msg}",
    welcomeBubbles: {welcome_bubbles_js},
    bubbleFirstDelayMs: {bubble_first_delay_ms},
    bubbleGapMs: {bubble_gap_ms},
    uploadGuide: "{safe_upload_guide}",
    commercePlatform: "{safe_commerce_platform}",
    commerceBadge: "{safe_commerce_badge}",
    isExpired: {is_expired_js},
    expiryWarning: {expiry_warning_js},
    remainingDays: {remaining_days_js},
    statusMessage: "{safe_status_msg}",
    apiBase: "{backend_origin}"
  }};

  const iconGraphicHtml = `{icon_graphic_html}`;
  let sessionId = localStorage.getItem("claim_chat_session_" + config.mallId) || "";

  const style = document.createElement("style");
  style.innerHTML = `
    @keyframes cosbotFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-5px); }}
    }}
    .fresh-widget-launcher {{
      position: fixed;
      bottom: {bottom_px}px;
      {horiz_css}
      cursor: pointer;
      z-index: 999999;
      user-select: none;
      font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Segoe UI", Roboto, sans-serif;
      animation: cosbotFloat 3.2s ease-in-out infinite;
      transition: all 0.22s ease;
    }}
    .fresh-widget-launcher:hover {{ filter: brightness(1.06); transform: scale(1.05); }}
    .fresh-widget-launcher.shape-cosbot_badge {{
      width: {badge_w}px; height: {badge_h}px; display: flex; flex-direction: column; align-items: center; justify-content: flex-start;
    }}
    .fresh-cosbot-ring {{
      width: {avatar_px}px; height: {avatar_px}px; border-radius: 50%; padding: 3px;
      background: linear-gradient(145deg, #FFFDF9 0%, #F3DFB6 48%, ${{config.primaryColor}} 100%);
      box-shadow: 0 10px 26px rgba(15, 23, 42, 0.22), inset 0 1px 2px rgba(255,255,255,0.95);
      display: flex; align-items: center; justify-content: center; box-sizing: border-box;
    }}
    .fresh-cosbot-inner {{
      width: 100%; height: 100%; border-radius: 50%;
      background: #FFFFFF;
      display: flex; align-items: center; justify-content: center; overflow: hidden;
    }}
    .fresh-cosbot-inner svg {{ width: 100%; height: 100%; }}
    .fresh-cosbot-label {{
      margin-top: -10px;
      background: linear-gradient(90deg, ${{config.primaryColor}} 0%, #D97706 100%);
      color: #FFFFFF; font-size: 10px; font-weight: 700; letter-spacing: -0.3px;
      line-height: 1.15;
      padding: 1px 9px; border-radius: 999px; border: 1.5px solid #FFFFFF;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.18); white-space: nowrap; z-index: 2;
    }}
    .fresh-widget-launcher.shape-sticker {{
      width: {avatar_px}px; height: {avatar_px}px; background: transparent; display: flex; flex-direction: column; align-items: center;
      filter: drop-shadow(0 6px 14px rgba(15,23,42,0.18));
    }}
    .fresh-widget-launcher.shape-sticker svg {{ width: {max(48, avatar_px - 8)}px; height: {max(48, avatar_px - 8)}px; }}
    .fresh-widget-launcher.shape-circle {{
      width: {avatar_px}px; height: {avatar_px}px; border-radius: 50%; background: transparent;
      filter: drop-shadow(0 6px 16px rgba(15, 23, 42, 0.22)); display: flex; align-items: center; justify-content: center;
    }}
    .fresh-widget-launcher.shape-circle svg {{ width: {max(48, avatar_px - 8)}px; height: {max(48, avatar_px - 8)}px; }}
    .fresh-widget-launcher.shape-pill {{
      background: #FFFFFF; border: 1.5px solid #E5D5B5; border-radius: 999px;
      padding: 6px 16px 6px 8px; display: flex; align-items: center; gap: 8px;
      box-shadow: 0 8px 22px rgba(15, 23, 42, 0.14); color: #141413; font-size: 13.5px; font-weight: 700;
    }}
    .fresh-widget-launcher.shape-pill svg {{ width: 38px; height: 38px; }}
    .fresh-bot-avatar-img {{ width: 100%; height: 100%; object-fit: cover; border-radius: 50%; }}

    /* Closed-chat teaser bubble (rotating industry prompts) */
    .fresh-teaser-bubble {{
      position: fixed;
      bottom: {teaser_bottom_px}px;
      {teaser_horiz_css}
      max-width: min(230px, calc(100vw - 110px));
      background: #111827;
      color: #F8FAFC;
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      padding: 10px 14px;
      font-size: 12.5px;
      font-weight: 700;
      line-height: 1.45;
      letter-spacing: -0.2px;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
      z-index: 999998;
      cursor: pointer;
      opacity: 0;
      transform: translateY(6px) scale(0.96);
      pointer-events: none;
      transition: opacity 0.35s ease, transform 0.35s ease;
      font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Segoe UI", Roboto, sans-serif;
    }}
    .fresh-teaser-bubble.visible {{
      opacity: 1;
      transform: translateY(0) scale(1);
      pointer-events: auto;
    }}
    .fresh-teaser-bubble::after {{
      content: "";
      position: absolute;
      bottom: 14px;
      {teaser_tail_side}: -6px;
      width: 12px; height: 12px;
      background: #111827;
      border-{teaser_tail_side}: 1px solid rgba(255, 255, 255, 0.08);
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
      transform: rotate(45deg);
    }}
    @media (max-width: 480px) {{
      .fresh-teaser-bubble {{
        max-width: min(190px, calc(100vw - 96px));
        font-size: 12px;
        padding: 9px 12px;
        bottom: {max(teaser_bottom_px - 8, bottom_px + 64)}px;
      }}
    }}

    /* Base Chat Window */
    .fresh-widget-window {{
      position: fixed; bottom: {win_bottom_px}px; {horiz_css} width: 360px; height: 720px;
      max-width: calc(100vw - 32px); max-height: calc(100vh - {win_bottom_px + 20}px);
      background: #ffffff; border-radius: 22px;
      border: 1px solid rgba(197, 160, 89, 0.28);
      box-shadow: 0 24px 60px rgba(15, 23, 42, 0.24);
      display: none; flex-direction: column; z-index: 999999; overflow: hidden;
      font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Segoe UI", Roboto, sans-serif;
      transition: bottom 0.22s ease, left 0.22s ease, right 0.22s ease;
    }}
    /* Mobile optimization: full-width chat on small screens */
    @media (max-width: 480px) {{
      .fresh-widget-window {{
        width: calc(100vw - 12px);
        height: calc(100vh - 20px);
        height: calc(100dvh - 20px);
        max-height: calc(100vh - 20px);
        max-height: calc(100dvh - 20px);
        bottom: 6px;
        left: 6px !important;
        right: 6px !important;
        border-radius: 16px;
      }}
      .fresh-widget-launcher.shape-cosbot_badge {{
        width: {mobile_badge_w}px; height: {mobile_badge_h}px;
      }}
      .fresh-cosbot-ring {{ width: {mobile_avatar_px}px; height: {mobile_avatar_px}px; }}
      .fresh-cosbot-label {{ font-size: 9.5px; padding: 1px 8px; margin-top: -9px; }}
      .fresh-msg {{ font-size: 12.5px; padding: 10px 12px; }}
      .fresh-input {{ font-size: 16px; padding: 10px 14px; min-height: 55px; border-radius: 8px; }}
      .fresh-widget-footer {{ padding-bottom: calc(12px + env(safe-area-inset-bottom, 0px)); }}
      .fresh-btn-send {{ width: 42px; height: 42px; }}
      .fresh-btn-send svg {{ width: 18px; height: 18px; }}
      .fresh-cosraw-btn {{ font-size: 12.5px; padding: 9px 8px; }}
      .fresh-contact-bar {{ font-size: 11px; }}
    }}
    @media (max-width: 360px) {{
      .fresh-widget-window {{
        width: calc(100vw - 8px);
        left: 4px !important;
        right: 4px !important;
      }}
      .fresh-msg {{ font-size: 12px; }}
    }}
    .fresh-widget-header {{
      background: linear-gradient(135deg, ${{config.primaryColor}} 0%, #2563EB 100%); color: #ffffff; padding: 15px 18px;
      display: flex; justify-content: space-between; align-items: center;
    }}
    .fresh-widget-window.tpl-cosraw_grid .fresh-widget-header {{
      background: linear-gradient(135deg, ${{config.primaryColor}} 0%, #3B82F6 100%);
    }}
    .fresh-header-left {{ display: flex; align-items: center; gap: 10px; }}
    .fresh-brand-pill {{
      background: rgba(255, 255, 255, 0.22); backdrop-filter: blur(4px); color: #FFFFFF; font-size: 12px; font-weight: 700;
      padding: 4px 10px; border-radius: 6px; letter-spacing: -0.2px;
      display: inline-flex; align-items: center; justify-content: center;
      max-width: 96px; min-height: 24px; overflow: hidden;
    }}
    .fresh-brand-pill.has-logo {{
      padding: 3px 6px; background: #FFFFFF; min-width: 36px; min-height: 28px;
    }}
    .fresh-brand-logo-img {{
      display: block; max-width: 84px; max-height: 24px; width: auto; height: auto;
      object-fit: contain; object-position: center;
    }}
    .fresh-widget-window.tpl-cosraw_grid .fresh-brand-pill {{
      background: #0284C7;
    }}
    .fresh-widget-window.tpl-cosraw_grid .fresh-brand-pill.has-logo {{
      background: #FFFFFF;
    }}
    .fresh-header-main-title {{ margin: 0; font-size: 16px; font-weight: 700; color: #FFFFFF; }}
    .fresh-header-controls {{ display: flex; align-items: center; gap: 14px; color: #CBD5E1; }}
    .fresh-widget-close {{ cursor: pointer; font-size: 22px; line-height: 1; opacity: 0.85; }}
    .fresh-widget-close:hover {{ opacity: 1; color: #FFFFFF; }}

    /* Template Overrides (10 Commercial UX Templates) */
    /* 2. floating_hero (첨부자료 1: 딥 히어로 헤더 + 겹침 플로팅 카드) */
    .fresh-widget-window.tpl-floating_hero .fresh-widget-header {{
      background: linear-gradient(135deg, #1E3A8A 0%, ${{config.primaryColor}} 100%);
      padding: 22px 18px 34px;
    }}
    .fresh-hero-floating-card {{
      margin-top: -28px; margin-bottom: 6px; background: #FFFFFF; border-radius: 14px;
      padding: 14px; box-shadow: 0 8px 20px rgba(15, 23, 42, 0.12); border: 1px solid #E2E8F0;
    }}
    /* 3. app_icon_matrix (첨부자료 2: 3x2 원형 컬러 아이콘 그리드 런처) */
    .fresh-icon-matrix {{
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; width: 96%; margin-top: 4px;
    }}
    .fresh-matrix-item {{
      background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 10px 6px;
      display: flex; flex-direction: column; align-items: center; gap: 6px; cursor: pointer;
      font-size: 11.5px; font-weight: 600; color: #1E293B; text-align: center;
      transition: transform 0.15s, border-color 0.15s;
    }}
    .fresh-matrix-item:hover {{ transform: translateY(-2px); border-color: ${{config.primaryColor}}; }}
    .fresh-matrix-circle {{
      width: 34px; height: 34px; border-radius: 50%; background: #EFF6FF;
      display: flex; align-items: center; justify-content: center; font-size: 16px;
    }}
    /* 4. tabbed_portal (첨부자료 IA: 상단 [홈 / AI상담 / A/S접수] 탭 바) */
    .fresh-portal-tabs {{
      display: flex; background: #F1F5F9; padding: 4px; border-radius: 10px; margin-bottom: 6px; width: 94%;
    }}
    .fresh-portal-tab {{
      flex: 1; text-align: center; padding: 6px 0; font-size: 12px; font-weight: 700;
      border-radius: 8px; cursor: pointer; color: #64748B;
    }}
    .fresh-portal-tab.active {{ background: #FFFFFF; color: #0F172A; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
    /* 5. step_wizard (단계별 피부문진 / A/S 자가진단 스텝퍼) */
    .fresh-step-bar {{
      display: flex; align-items: center; justify-content: space-between;
      background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 10px;
      padding: 8px 12px; font-size: 11.5px; font-weight: 700; color: #1D4ED8; width: 92%;
    }}
    /* 6. kakao_yellow (카카오톡 알림톡 감성 옐로우 & 파스텔블루) */
    .fresh-widget-window.tpl-kakao_yellow .fresh-widget-header {{
      background: #FEE500; color: #191919;
    }}
    .fresh-widget-window.tpl-kakao_yellow .fresh-header-main-title {{ color: #191919; }}
    .fresh-widget-window.tpl-kakao_yellow .fresh-brand-pill {{ background: #191919; color: #FEE500; }}
    .fresh-widget-window.tpl-kakao_yellow .fresh-widget-body {{ background: #BACEE0; }}
    .fresh-widget-window.tpl-kakao_yellow .fresh-msg.user {{ background: #FEE500; color: #191919; font-weight: 600; }}
    /* 7. channel_card & 8. commerce_showcase */
    .fresh-widget-window.tpl-channel_card .fresh-widget-header,
    .fresh-widget-window.tpl-commerce_showcase .fresh-widget-header {{
      background: linear-gradient(135deg, ${{config.primaryColor}} 0%, #6366F1 100%);
    }}
    /* 9. glass_dark */
    .fresh-widget-window.tpl-glass_dark {{ background: #0F172A; border: 1px solid #1E293B; }}
    .fresh-widget-window.tpl-glass_dark .fresh-widget-body {{ background: #0B1120; color: #F1F5F9; }}
    .fresh-widget-window.tpl-glass_dark .fresh-msg.bot {{ background: #1E293B; color: #F8FAFC; border-color: #334155; }}
    .fresh-widget-window.tpl-glass_dark .fresh-cosraw-btn {{ background: #1E293B; color: #E2E8F0; border-color: #334155; }}
    .fresh-widget-window.tpl-glass_dark .fresh-bot-meta-name {{ color: #E2E8F0; }}
    .fresh-widget-window.tpl-glass_dark .fresh-widget-footer,
    .fresh-widget-window.tpl-glass_dark .fresh-contact-bar {{ background: #0F172A; border-top-color: #1E293B; color: #94A3B8; }}
    /* 10. luxury_editorial (명품 블랙 & 골드) */
    .fresh-widget-window.tpl-luxury_editorial .fresh-widget-header {{
      background: #09090B; border-bottom: 1.5px solid #D4AF37;
    }}
    .fresh-widget-window.tpl-luxury_editorial .fresh-brand-pill {{
      background: #D4AF37; color: #09090B;
    }}
    .fresh-widget-window.tpl-luxury_editorial .fresh-cosraw-btn {{
      border-color: #D4AF37; color: #18181B; background: #FFFBEB;
    }}

    .fresh-widget-banner {{
      padding: 10px 14px; font-size: 12px; font-weight: 600; line-height: 1.4;
      border-bottom: 1px solid #FDE68A; background: #FFFBEB; color: #92400E;
    }}
    .fresh-widget-banner.expired {{ background: #FEF2F2; border-bottom-color: #FECACA; color: #991B1B; }}
    .fresh-widget-body {{
      flex: 1; padding: 18px 16px; overflow-y: auto; display: flex; flex-direction: column; gap: 14px; background: #F8FAFC;
    }}
    .fresh-bot-block {{ display: flex; flex-direction: column; align-items: flex-start; gap: 6px; width: 100%; }}
    .fresh-bot-meta {{ display: flex; align-items: center; gap: 7px; }}
    .fresh-bot-sq-avatar {{
      width: 28px; height: 28px; border-radius: 50%; background: transparent;
      display: flex; align-items: center; justify-content: center; overflow: hidden;
    }}
    .fresh-bot-sq-avatar svg {{ width: 28px; height: 28px; }}
    .fresh-bot-meta-name {{ font-size: 12px; font-weight: 700; color: #1E293B; }}
    .fresh-bot-meta-time {{ font-size: 11.5px; color: #94A3B8; }}
    .fresh-msg {{
      max-width: 88%; padding: 11px 14px; border-radius: 14px; font-size: 13px; line-height: 1.6;
      word-break: keep-all; overflow-wrap: break-word; white-space: pre-wrap;
    }}
    .fresh-msg.bot {{
      background: #FFFFFF; color: #1E293B; border: 1px solid #E2E8F0;
      box-shadow: 0 1px 3px rgba(0,0,0,0.03); border-top-left-radius: 4px;
      white-space: normal;
    }}
    .fresh-msg.bot strong {{ font-weight: 700; color: #0F172A; }}
    .fresh-bot-li {{
      position: relative; padding-left: 0.95em; margin: 0.28em 0; color: #1E293B;
    }}
    .fresh-bot-li::before {{
      content: "·"; position: absolute; left: 0; top: 0; color: #64748B; font-weight: 700;
    }}
    .fresh-msg.user {{ background: ${{config.primaryColor}}; color: #FFFFFF; align-self: flex-end; border-bottom-right-radius: 4px; }}
    .fresh-cosraw-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; width: 94%; margin-top: 2px; }}
    .fresh-cosraw-btn {{
      background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 10px; padding: 9px 8px;
      font-size: 12px; font-weight: 600; color: #1E293B; cursor: pointer; text-align: center;
      transition: all 0.15s ease; box-shadow: 0 1px 2px rgba(0,0,0,0.02);
      white-space: pre-line; line-height: 1.35;
    }}
    .fresh-cosraw-btn:hover {{ border-color: #0284C7; background: #F0F9FF; color: #0284C7; }}
    .fresh-cosraw-btn.full-span {{ grid-column: 1 / -1; }}
    .fresh-chips-row {{ display: flex; gap: 6px; flex-wrap: wrap; margin-top: 4px; }}
    .fresh-chip {{
      background: #EFF6FF; border: 1px solid #BFDBFE; color: #1D4ED8;
      border-radius: 999px; padding: 6px 12px; font-size: 12px; font-weight: 600; cursor: pointer;
      word-break: keep-all; overflow-wrap: break-word; text-align: left;
    }}
    .fresh-showcase-banner {{
      background: linear-gradient(90deg, #FDF2F8 0%, #FCE7F3 100%);
      border: 1px solid #FBCFE8; border-radius: 12px; padding: 10px 12px; font-size: 12px; color: #831843; width: 94%;
    }}
    /* Slim product carousel: image + price; card = detail, bag = buy */
    .fresh-card-carousel-wrap {{
      position: relative; width: 94%; align-self: flex-start; margin-top: 2px;
    }}
    .fresh-card-carousel {{
      display: flex; gap: 10px; overflow-x: auto; scroll-snap-type: x mandatory;
      -webkit-overflow-scrolling: touch; scrollbar-width: thin; padding: 2px 2px 8px;
    }}
    .fresh-card-carousel::-webkit-scrollbar {{ height: 4px; }}
    .fresh-card-carousel::-webkit-scrollbar-thumb {{ background: #CBD5E1; border-radius: 999px; }}
    .fresh-carousel-nav {{
      position: absolute; top: 32%; transform: translateY(-50%); z-index: 2;
      width: 24px; height: 24px; border-radius: 50%; border: 1px solid #E2E8F0;
      background: rgba(255,255,255,0.95); color: #475569; cursor: pointer;
      display: flex; align-items: center; justify-content: center; font-size: 14px; line-height: 1;
      box-shadow: 0 1px 4px rgba(15,23,42,0.08); padding: 0;
    }}
    .fresh-carousel-nav.prev {{ left: -4px; }}
    .fresh-carousel-nav.next {{ right: -4px; }}
    .fresh-carousel-nav[hidden] {{ display: none; }}
    .fresh-product-card {{
      flex: 0 0 96px; width: 96px; max-width: 96px; scroll-snap-align: start;
      background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 8px; padding: 0;
      box-shadow: 0 1px 3px rgba(15,23,42,0.05); font-size: 11px;
      display: flex; flex-direction: column; overflow: hidden; cursor: pointer;
    }}
    .fresh-product-card .pc-media {{
      position: relative; width: 100%; height: 84px; background: #F3F4F6;
      border-bottom: 1px solid #F1F5F9; overflow: hidden; flex-shrink: 0;
    }}
    .fresh-product-card .pc-media img {{
      width: 100%; height: 100%; object-fit: cover; display: block;
    }}
    .fresh-product-card .pc-bag {{
      position: absolute; top: 4px; right: 4px; width: 22px; height: 22px; border-radius: 50%;
      border: none; background: rgba(255,255,255,0.95); color: #0F172A; cursor: pointer;
      display: flex; align-items: center; justify-content: center;
      box-shadow: 0 1px 3px rgba(15,23,42,0.12); padding: 0;
    }}
    .fresh-product-card .pc-bag svg {{ width: 11px; height: 11px; }}
    .fresh-product-card .pc-meta {{ padding: 5px 6px 6px; display: flex; flex-direction: column; gap: 1px; }}
    .fresh-product-card .pc-title {{
      margin: 0; font-size: 10.5px; color: #111827; line-height: 1.25; font-weight: 700;
      display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical;
      overflow: hidden; word-break: keep-all;
    }}
    .fresh-product-card .price {{ font-weight: 800; color: #111827; font-size: 12px; }}
    .fresh-product-card .price-row {{ display:flex; flex-wrap:wrap; align-items:center; gap:3px; }}
    .fresh-product-card .price-orig {{ font-size:9px; color:#9CA3AF; text-decoration:line-through; font-weight:500; }}
    .fresh-product-card .sale-badge {{ font-size:9px; font-weight:800; color:#B91C1C; background:#FEF2F2; padding:1px 4px; border-radius:999px; }}
    .fresh-product-card .pc-feat {{
      margin: 0; font-size: 10px; color: #64748B; line-height: 1.3; font-weight: 500;
      display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
    }}
    .fresh-follow-chips {{ width: 94%; align-self: flex-start; margin-top: 4px; }}
    .fresh-contact-bar {{
      background: #F8FAFC; border-top: 1px solid #E2E8F0; padding: 7px 14px;
      text-align: center; font-size: 11.5px; color: #64748B;
    }}
    .fresh-contact-bar a {{ color: #4F46E5; text-decoration: underline; }}
    .fresh-widget-footer {{
      padding: 10px 12px 12px; border-top: 1px solid #E2E8F0; background: #FFFFFF;
      display: flex; flex-direction: column; gap: 6px;
    }}
    .fresh-input-row {{ display: flex; gap: 8px; align-items: center; }}
    .fresh-input {{
      flex: 1; border: 1.5px solid #0284C7; border-radius: 8px;
      padding: 10px 14px; font-size: 14px; outline: none; color: #1E293B;
      min-height: 55px; max-height: 140px; line-height: 1.5;
      resize: none; overflow-y: auto; font-family: inherit;
    }}
    .fresh-btn-send {{
      width: 46px; height: 46px; border-radius: 50%; background: ${{config.primaryColor}}; color: #ffffff;
      border: none; display: flex; align-items: center; justify-content: center; cursor: pointer; flex-shrink: 0;
      box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12);
    }}
    .fresh-btn-send svg {{ width: 20px; height: 20px; fill: #FFFFFF; margin-left: 2px; }}
    .fresh-upload-btn {{
      background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 8px; padding: 5px 10px;
      font-size: 11.5px; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 6px; color: #475569;
    }}
    .fresh-order-lookup-box {{
      background: linear-gradient(145deg, #FFFDF9 0%, #FFF8EC 100%);
      border: 1.5px solid #E5C17B; border-radius: 14px; padding: 13px 14px;
      width: 100%; box-sizing: border-box;
      box-shadow: 0 4px 14px rgba(180, 83, 9, 0.08);
      display: flex; flex-direction: column; gap: 8px;
    }}
    .fresh-order-box-header {{
      display: flex; justify-content: space-between; align-items: center; gap: 6px;
    }}
    .fresh-order-box-title {{
      font-size: 13.5px; font-weight: 800; color: #1E293B; letter-spacing: -0.2px;
    }}
    .fresh-order-box-badge {{
      font-size: 10.5px; font-weight: 800; color: #92400E;
      background: #FEF3C7; border: 1px solid #FDE68A;
      padding: 2.5px 8px; border-radius: 999px; white-space: nowrap;
    }}
    .fresh-order-box-desc {{
      font-size: 11.5px; color: #64748B; line-height: 1.4;
    }}
    .fresh-order-box-row {{
      display: flex; gap: 6px; align-items: center;
    }}
    .fresh-order-input {{
      flex: 1; height: 36px; border: 1.5px solid #CBD5E1; border-radius: 9px;
      padding: 0 11px; font-size: 12.5px; outline: none; background: #FFFFFF; color: #1E293B;
      box-sizing: border-box;
    }}
    .fresh-order-input:focus {{ border-color: ${{config.primaryColor}}; box-shadow: 0 0 0 2px rgba(2,132,199,0.12); }}
    .fresh-order-btn {{
      height: 36px; padding: 0 13px; border-radius: 9px; border: none;
      background: ${{config.primaryColor}}; color: #FFFFFF;
      font-size: 12.5px; font-weight: 800; cursor: pointer; white-space: nowrap;
    }}
    .fresh-order-quick-row {{
      display: grid; grid-template-columns: 1fr 1fr; gap: 6px; margin-top: 2px;
    }}
    .fresh-order-mini-btn {{
      background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px;
      padding: 6.5px 8px; font-size: 11.5px; font-weight: 700; color: #334155;
      cursor: pointer; text-align: center; transition: all 0.15s ease;
    }}
    .fresh-order-mini-btn:hover {{
      border-color: ${{config.primaryColor}}; color: ${{config.primaryColor}}; background: #F8FAFC;
    }}
  `;
  document.head.appendChild(style);

  // Build Launcher
  const launcher = document.createElement("div");
  launcher.className = "fresh-widget-launcher shape-" + config.launcherShape;

  if (config.launcherShape === "cosbot_badge") {{
    launcher.innerHTML = `
      <div class="fresh-cosbot-ring"><div class="fresh-cosbot-inner">${{iconGraphicHtml}}</div></div>
      <div class="fresh-cosbot-label">${{config.botLabel}}</div>
    `;
  }} else if (config.launcherShape === "pill") {{
    launcher.innerHTML = `<div class="fresh-bot-sq-avatar">${{iconGraphicHtml}}</div><span>${{config.botLabel}}</span>`;
  }} else if (config.launcherShape === "sticker") {{
    launcher.innerHTML = `${{iconGraphicHtml}}<div class="fresh-cosbot-label" style="margin-top:-6px;">${{config.botLabel}}</div>`;
  }} else {{
    launcher.innerHTML = iconGraphicHtml;
  }}

  let bannerHtml = "";
  if (config.isExpired) {{
    bannerHtml = `<div class="fresh-widget-banner expired">⛔ [기간 만료 안내] ${{config.statusMessage}}</div>`;
  }} else if (config.expiryWarning) {{
    bannerHtml = `<div class="fresh-widget-banner">${{config.statusMessage}}</div>`;
  }}

  const expiredBodyMessage = "⛔ <b>[서비스 이용기간 만료 안내]</b><br>무료 체험(또는 구독) 사용기한이 만료되어 AI 상담 및 사진 판독 기능이 일시 중단되었습니다.<br><br>스토어 관리자께서는 챗봇공장 관리자에게 기한 연장을 요청해 주시기 바랍니다.";

  const disabledAttr = config.isExpired ? "disabled" : "";
  const inputPlaceholder = config.isExpired ? "사용기한이 만료되어 입력할 수 없습니다." : config.inputPlaceholder;

  // Build Template-Specific Header/Top & Quick Action Area (10 Commercial Templates)
  let orderLookupBoxHtml = "";
  if (config.commercePlatform && config.commercePlatform !== "none") {{
    orderLookupBoxHtml = `
      <div class="fresh-order-lookup-box">
        <div class="fresh-order-box-header">
          <span class="fresh-order-box-title">📦 실시간 주문 · 배송 · A/S 조회</span>
          <span class="fresh-order-box-badge">${{config.commerceBadge}}</span>
        </div>
        <div class="fresh-order-box-desc">주문번호를 입력하시면 실시간 배송 상태와 반품·교환·A/S 가능 여부를 즉시 확인합니다.</div>
        <div class="fresh-order-box-row">
          <input type="text" id="dyn-order-input" class="fresh-order-input" placeholder="주문번호 입력 (예: ORD-NORMAL)" ${{disabledAttr}} />
          <button type="button" id="dyn-order-btn" class="fresh-order-btn" ${{disabledAttr}}>🔍 조회</button>
        </div>
        <div class="fresh-order-quick-row">
          <button type="button" class="fresh-order-mini-btn" data-order-q="ORD-NORMAL" ${{disabledAttr}}>🚚 내 주문·배송 조회</button>
          <button type="button" class="fresh-order-mini-btn" data-q="📸 사진 판독" ${{disabledAttr}}>📸 파손·불량 A/S 접수</button>
        </div>
      </div>
    `;
  }}

  let topExtraHtml = "";
  let templateQuickAreaHtml = "";
  const btns = config.quickButtons || [];

  if (!config.isExpired && btns.length > 0) {{
    if (config.chatTemplate === "floating_hero") {{
      const gridItems = btns.map((label, idx) => {{
        const spanClass = (idx === btns.length - 1 && btns.length % 2 === 1) ? "full-span" : "";
        return `<button type="button" class="fresh-cosraw-btn ${{spanClass}}" data-q="${{label}}">${{label}}</button>`;
      }}).join("");
      topExtraHtml = `<div class="fresh-hero-floating-card"><b>✨ ${{config.title}} VIP 라운지</b><br><span style="font-size:12px;color:#64748B;">원하시는 빠른 서비스를 선택해 주세요.</span></div>`;
      templateQuickAreaHtml = `<div class="fresh-cosraw-grid">${{gridItems}}</div>`;
    }} else if (config.chatTemplate === "app_icon_matrix") {{
      const matrixItems = btns.map(label => {{
        const emoji = Array.from(label)[0] || "✨";
        const textOnly = label.slice(emoji.length).trim() || label;
        return `<div class="fresh-matrix-item" data-q="${{label}}"><div class="fresh-matrix-circle">${{emoji}}</div><span>${{textOnly}}</span></div>`;
      }}).join("");
      templateQuickAreaHtml = `<div class="fresh-icon-matrix">${{matrixItems}}</div>`;
    }} else if (config.chatTemplate === "tabbed_portal") {{
      topExtraHtml = `
        <div class="fresh-portal-tabs">
          <div class="fresh-portal-tab active">🏠 홈 메뉴</div>
          <div class="fresh-portal-tab">💬 실시간 상담</div>
          <div class="fresh-portal-tab" data-q="📸 사진 판독">📸 A/S 판독</div>
        </div>
      `;
      const gridItems = btns.map((label, idx) => {{
        const spanClass = (idx === btns.length - 1 && btns.length % 2 === 1) ? "full-span" : "";
        return `<button type="button" class="fresh-cosraw-btn ${{spanClass}}" data-q="${{label}}">${{label}}</button>`;
      }}).join("");
      templateQuickAreaHtml = `<div class="fresh-cosraw-grid">${{gridItems}}</div>`;
    }} else if (config.chatTemplate === "step_wizard") {{
      topExtraHtml = `<div class="fresh-step-bar"><span>STEP 1. 상담 유형 선택</span><span>➔</span><span>STEP 2. AI 맞춤 진단</span></div>`;
      const gridItems = btns.map((label, idx) => {{
        const spanClass = (idx === btns.length - 1 && btns.length % 2 === 1) ? "full-span" : "";
        return `<button type="button" class="fresh-cosraw-btn ${{spanClass}}" data-q="${{label}}">${{label}}</button>`;
      }}).join("");
      templateQuickAreaHtml = `<div class="fresh-cosraw-grid">${{gridItems}}</div>`;
    }} else if (config.chatTemplate === "commerce_showcase") {{
      const chipItems = btns.map(label => `<button type="button" class="fresh-chip" data-q="${{label}}">${{label}}</button>`).join("");
      templateQuickAreaHtml = `
        <div class="fresh-showcase-banner">✨ <b>${{config.botName}}</b> 맞춤 추천 & 실시간 인기 카운슬링</div>
        <div class="fresh-chips-row">${{chipItems}}</div>
      `;
    }} else if (config.chatTemplate === "channel_card" || config.chatTemplate === "minimal_clean") {{
      const chipItems = btns.map(label => `<button type="button" class="fresh-chip" data-q="${{label}}">${{label}}</button>`).join("");
      templateQuickAreaHtml = `<div class="fresh-chips-row">${{chipItems}}</div>`;
    }} else {{
      // Default: cosraw_grid, glass_dark, kakao_yellow, luxury_editorial
      const btnItems = btns.map((label, idx) => {{
        const isLastOdd = (idx === btns.length - 1) && (btns.length % 2 === 1);
        const spanClass = isLastOdd ? "full-span" : "";
        return `<button type="button" class="fresh-cosraw-btn ${{spanClass}}" data-q="${{label}}">${{label}}</button>`;
      }}).join("");
      templateQuickAreaHtml = `<div class="fresh-cosraw-grid">${{btnItems}}</div>`;
    }}
  }}

  const chatWindow = document.createElement("div");
  chatWindow.className = "fresh-widget-window tpl-" + config.chatTemplate;
  chatWindow.innerHTML = `
    <div class="fresh-widget-header">
      <div class="fresh-header-left">
        {brand_pill_html}
        <h3 class="fresh-header-main-title">${{config.headerTitle}}</h3>
      </div>
      <div class="fresh-header-controls">
        <span style="font-size:16px;letter-spacing:1px;">&middot;&middot;&middot;</span>
        <div class="fresh-widget-close" id="dyn-close">&times;</div>
      </div>
    </div>
    ${{bannerHtml}}
    <div class="fresh-widget-body" id="dyn-messages">
      ${{orderLookupBoxHtml}}
      ${{topExtraHtml}}
      <div id="dyn-welcome-slot"></div>
      <div id="dyn-quick-area" style="display:none;">${{templateQuickAreaHtml}}</div>
    </div>
    <div class="fresh-widget-footer">
      <input type="file" id="dyn-file" accept="image/*" style="display:none;" ${{disabledAttr}} />
      <div class="fresh-input-row" style="align-items:flex-end;">
        <textarea class="fresh-input" id="dyn-input" placeholder="${{inputPlaceholder}}" ${{disabledAttr}} rows="2"></textarea>
        <button class="fresh-btn-send" id="dyn-send" ${{disabledAttr}} title="전송">
          <svg viewBox="0 0 24 24"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>
        </button>
      </div>
      <div class="fresh-contact-bar" style="border-top:none; padding-top:4px;">
        고객문의 <a href="mailto:${{config.contactEmail}}">${{config.contactEmail}}</a> &middot; ${{config.businessHours}}
      </div>
    </div>
  `;

  document.body.appendChild(launcher);
  document.body.appendChild(chatWindow);

  const teaserBubble = document.createElement("div");
  teaserBubble.className = "fresh-teaser-bubble";
  teaserBubble.setAttribute("role", "status");
  document.body.appendChild(teaserBubble);

  const messagesContainer = chatWindow.querySelector("#dyn-messages");
  const userInput = chatWindow.querySelector("#dyn-input");
  const sendBtn = chatWindow.querySelector("#dyn-send");
  const fileInput = chatWindow.querySelector("#dyn-file");
  const uploadBtn = chatWindow.querySelector("#dyn-upload-btn");
  const closeBtn = chatWindow.querySelector("#dyn-close");

  let teaserTimer = null;
  let teaserIdx = 0;
  let teaserShows = 0;
  const teaserMaxShows = Math.max(1, Math.min(20, Number(config.teaserMaxShows) || 4));
  const teaserFirstDelayMs = Math.max(0, Number(config.teaserFirstDelayMs) || 12000);
  const teaserVisibleMs = Math.max(0, Number(config.teaserVisibleMs) || 4500);
  const teaserGapMs = Math.max(0, Number(config.teaserGapMs) || 32000);
  function hideTeaser() {{
    teaserBubble.classList.remove("visible");
  }}
  function showTeaserLine() {{
    const lines = config.teaserPrompts || [];
    if (config.isExpired || !lines.length) return;
    if (chatWindow.style.display === "flex") return;
    if (teaserShows >= teaserMaxShows) return;
    teaserBubble.textContent = lines[teaserIdx % lines.length];
    teaserIdx += 1;
    teaserShows += 1;
    teaserBubble.classList.add("visible");
  }}
  function scheduleTeaserLoop() {{
    if (teaserTimer) clearTimeout(teaserTimer);
    if (config.isExpired || !(config.teaserPrompts || []).length) return;
    const tick = () => {{
      if (chatWindow.style.display === "flex") {{
        hideTeaser();
        teaserTimer = setTimeout(tick, 8000);
        return;
      }}
      if (teaserShows >= teaserMaxShows) return;
      showTeaserLine();
      teaserTimer = setTimeout(() => {{
        hideTeaser();
        if (teaserShows >= teaserMaxShows) return;
        teaserTimer = setTimeout(tick, teaserGapMs);
      }}, teaserVisibleMs);
    }};
    teaserTimer = setTimeout(tick, teaserFirstDelayMs);
  }}
  scheduleTeaserLoop();

  let welcomeStarted = false;
  function appendWelcomeBubbleHtml(html) {{
    const slot = messagesContainer.querySelector("#dyn-welcome-slot");
    if (!slot) return;
    const block = document.createElement("div");
    block.className = "fresh-bot-block";
    block.innerHTML = `
      <div class="fresh-bot-meta">
        <div class="fresh-bot-sq-avatar">${{iconGraphicHtml}}</div>
        <span class="fresh-bot-meta-name">${{config.botName}}</span>
        <span class="fresh-bot-meta-time">방금 전</span>
      </div>
      <div class="fresh-msg bot">${{html}}</div>
    `;
    slot.appendChild(block);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }}
  function bindQuickAreaClicks() {{
    chatWindow.querySelectorAll("#dyn-quick-area [data-q]").forEach(btn => {{
      if (btn.dataset.bound === "1") return;
      btn.dataset.bound = "1";
      btn.addEventListener("click", () => {{
        const qText = btn.getAttribute("data-q");
        if (qText.includes("사진") || qText.includes("판독")) {{
          fileInput.click();
        }} else if (qText.includes("다른 질문")) {{
          userInput.focus();
        }} else {{
          userInput.value = qText;
          sendMessage();
        }}
      }});
    }});
  }}
  function startWelcomeSequence() {{
    if (welcomeStarted) return;
    welcomeStarted = true;
    const slot = messagesContainer.querySelector("#dyn-welcome-slot");
    const quick = messagesContainer.querySelector("#dyn-quick-area");
    if (config.isExpired) {{
      appendWelcomeBubbleHtml(expiredBodyMessage);
      return;
    }}
    const bubbles = (config.welcomeBubbles && config.welcomeBubbles.length)
      ? config.welcomeBubbles
      : [String(config.welcomeMessage || "").replace(/\\\\n/g, "<br>")];
    const firstDelay = Math.max(0, Number(config.bubbleFirstDelayMs) || 0);
    const gap = Math.max(0, Number(config.bubbleGapMs) || 0);
    let i = 0;
    const tick = () => {{
      if (i >= bubbles.length) {{
        if (quick) {{
          quick.style.display = "";
          bindQuickAreaClicks();
        }}
        return;
      }}
      const raw = String(bubbles[i] || "");
      appendWelcomeBubbleHtml(raw.replace(/\\n/g, "<br>"));
      i += 1;
      setTimeout(tick, gap);
    }};
    setTimeout(tick, firstDelay);
  }}

  teaserBubble.addEventListener("click", () => {{
    hideTeaser();
    chatWindow.style.display = "flex";
    startWelcomeSequence();
    if (!config.isExpired) userInput.focus();
  }});

  launcher.addEventListener("click", () => {{
    chatWindow.style.display = chatWindow.style.display === "flex" ? "none" : "flex";
    if (chatWindow.style.display === "flex") {{
      hideTeaser();
      startWelcomeSequence();
      if (!config.isExpired) userInput.focus();
    }} else {{
      scheduleTeaserLoop();
    }}
  }});
  closeBtn.addEventListener("click", () => {{
    chatWindow.style.display = "none";
    scheduleTeaserLoop();
  }});
  // Showroom preview opens via style.display=flex without launcher click
  try {{
    new MutationObserver(() => {{
      if (chatWindow.style.display === "flex") startWelcomeSequence();
    }}).observe(chatWindow, {{ attributes: true, attributeFilter: ["style"] }});
  }} catch (_e) {{}}

  chatWindow.querySelectorAll("[data-q]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      const qText = btn.getAttribute("data-q");
      if (qText.includes("사진") || qText.includes("판독")) {{
        fileInput.click();
      }} else if (qText.includes("다른 질문")) {{
        userInput.focus();
      }} else {{
        userInput.value = qText;
        sendMessage();
      }}
    }});
  }});

  const orderInput = chatWindow.querySelector("#dyn-order-input");
  const orderBtn = chatWindow.querySelector("#dyn-order-btn");
  function runOrderBoxLookup(overrideOrderNo) {{
    if (config.isExpired) return;
    const val = (overrideOrderNo || (orderInput ? orderInput.value.trim() : "")).trim();
    if (!val) {{
      if (orderInput) {{
        orderInput.focus();
        orderInput.style.borderColor = "#EA580C";
        setTimeout(() => {{ orderInput.style.borderColor = ""; }}, 1400);
      }}
      return;
    }}
    if (orderInput) orderInput.value = "";
    userInput.value = "주문/배송 조회 요청 (" + val + ")";
    sendMessage();
  }}
  if (orderBtn) {{
    orderBtn.addEventListener("click", () => runOrderBoxLookup());
  }}
  if (orderInput) {{
    orderInput.addEventListener("keydown", (e) => {{
      if (e.key === "Enter") runOrderBoxLookup();
    }});
  }}
  chatWindow.querySelectorAll("[data-order-q]").forEach(btn => {{
    btn.addEventListener("click", () => {{
      const sampleOrd = btn.getAttribute("data-order-q") || "ORD-NORMAL";
      runOrderBoxLookup(sampleOrd);
    }});
  }});

  function formatBotHtml(text) {{
    // Escape first, then apply typography-only emphasis (bold + bullets). No color markup.
    let s = String(text == null ? "" : text);
    s = s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    s = s.replace(/\\*\\*([^*\\n]+)\\*\\*/g, "<strong>$1</strong>");
    s = s.replace(/^[-_\u00b7\u2022]\\s+(.+)$/gm, '<div class="fresh-bot-li">$1</div>');
    s = s.replace(/\\n/g, "<br>");
    s = s.replace(/(?:<br>\\s*)+(?=<div class="fresh-bot-li">)/g, "");
    s = s.replace(/(<\\/div>)(?:<br>\\s*)+/g, "$1");
    return s;
  }}

  function appendMessage(text, sender) {{
    if (sender === "bot") {{
      const block = document.createElement("div");
      block.className = "fresh-bot-block";
      block.innerHTML = `
        <div class="fresh-bot-meta">
          <div class="fresh-bot-sq-avatar">${{iconGraphicHtml}}</div>
          <span class="fresh-bot-meta-name">${{config.botName}}</span>
          <span class="fresh-bot-meta-time">방금 전</span>
        </div>
      `;
      const msg = document.createElement("div");
      msg.className = "fresh-msg bot";
      msg.innerHTML = formatBotHtml(text);
      block.appendChild(msg);
      messagesContainer.appendChild(block);
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
      return msg;
    }} else {{
      const msg = document.createElement("div");
      msg.className = "fresh-msg user";
      const esc = String(text == null ? "" : text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
      msg.innerHTML = esc.replace(/\\n/g, "<br>");
      messagesContainer.appendChild(msg);
      messagesContainer.scrollTop = messagesContainer.scrollHeight;
      return msg;
    }}
  }}

  function openProductUrl(url) {{
    if (!url) return;
    try {{ window.open(url, "_blank", "noopener"); }} catch (e) {{ window.location.href = url; }}
  }}

  function bindFollowChips(rowEl) {{
    if (!rowEl) return;
    rowEl.querySelectorAll("[data-q]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        const qText = btn.getAttribute("data-q");
        if (!qText) return;
        userInput.value = qText;
        sendMessage();
      }});
    }});
  }}

  function appendFollowChips(cards) {{
    const firstTitle = (cards[0] && cards[0].title) ? String(cards[0].title) : "";
    const shortTitle = firstTitle.length > 16 ? firstTitle.slice(0, 16) + "…" : firstTitle;
    const ind = String(config.industry || "").toLowerCase();
    let chips = [];
    if (ind.includes("beauty") || ind.includes("cosmetic")) {{
      chips = [
        shortTitle ? `💧 ${{shortTitle}} 사용법&루틴` : "💧 올바른 사용법 및 뷰티 루틴",
        "🌿 민감성 피부도 안심하고 쓸 수 있나요?",
        "✨ 함께 쓰면 시너지 나는 추천템"
      ];
    }} else if (ind.includes("fresh") || ind.includes("food") || ind.includes("농수산")) {{
      chips = [
        shortTitle ? `❄️ ${{shortTitle}} 신선 보관법` : "❄️ 최적의 보관법 및 섭취 팁",
        "🚚 당일 출고 및 배송 일정 안내",
        "🎁 선물용/세트 구성 추천"
      ];
    }} else if (ind.includes("fashion") || ind.includes("의류")) {{
      chips = [
        shortTitle ? `📏 ${{shortTitle}} 사이즈&핏 팁` : "📏 상세 사이즈 및 핏 가이드",
        "✨ 어울리는 코디 아이템 추천",
        "🔄 교환 및 반품 규정 안내"
      ];
    }} else if (ind.includes("elec") || ind.includes("가전")) {{
      chips = [
        shortTitle ? `⚙️ ${{shortTitle}} 스펙&호환성` : "⚙️ 주요 스펙 및 호환 기기",
        "🛠️ A/S 보증 및 자가진단 안내",
        "💬 함께 쓰기 좋은 주변기기"
      ];
    }} else if (ind.includes("pet") || ind.includes("반려")) {{
      chips = [
        shortTitle ? `🐾 ${{shortTitle}} 급여/연령 기준` : "🐾 권장 연령 및 급여 팁",
        "🌿 알레르기 및 주요 성분 안내",
        "📦 배송 및 정기배송 문의"
      ];
    }} else {{
      chips = [
        shortTitle ? `✨ ${{shortTitle}} 핵심 특징` : "✨ 핵심 특징 및 사용 팁",
        "💬 함께 둘러보기 좋은 추천 제품",
        "🚚 배송 및 교환/환불 정책"
      ];
    }}
    const row = document.createElement("div");
    row.className = "fresh-chips-row fresh-follow-chips";
    row.innerHTML = chips.map(label =>
      `<button type="button" class="fresh-chip" data-q="${{label.replace(/"/g, "&quot;")}}">${{label}}</button>`
    ).join("");
    messagesContainer.appendChild(row);
    bindFollowChips(row);
  }}

  function appendIntakeChips(botText) {{
    const txt = String(botText || "");
    const isQuestion = txt.includes("?") || txt.includes("어떤") || txt.includes("알려주") || txt.includes("고민") || txt.includes("타입") || txt.includes("선택") || txt.includes("원하시") || txt.includes("루틴");
    if (!isQuestion) return;
    const ind = String(config.industry || "").toLowerCase();
    let chips = [];
    if (ind.includes("beauty") || ind.includes("cosmetic")) {{
      chips = [
        "💧 건성 / 속건조 피부예요",
        "✨ 지성 / 트러블 피부예요",
        "🌿 민감성 / 진정 케어 원해요",
        "⏳ 탄력 / 주름 개선 원해요"
      ];
    }} else if (ind.includes("fresh") || ind.includes("food") || ind.includes("농수산")) {{
      chips = [
        "❄️ 보관법 및 유통기한 안내",
        "🚚 당일 출고 배송 일정",
        "🎁 선물 세트 추천해줘"
      ];
    }} else if (ind.includes("fashion") || ind.includes("의류")) {{
      chips = [
        "📏 사이즈 및 핏 추천해줘",
        "🔄 무료 사이즈 맞교환 신청",
        "🧵 소재 및 세탁 관리법"
      ];
    }} else if (ind.includes("elec") || ind.includes("가전")) {{
      chips = [
        "⚡ 전원/작동 자가진단",
        "🛠️ A/S 무상 보증 안내",
        "📦 배송 현황 조회"
      ];
    }} else if (ind.includes("pet") || ind.includes("반려")) {{
      chips = [
        "🐶 자견 / 어린 반려견 사료",
        "🐕 성견 / 알레르기 케어 사료",
        "📐 하네스 / 의류 사이즈 문의"
      ];
    }} else {{
      chips = [
        "✨ 인기 베스트 상품 추천",
        "📦 주문 / 배송 일정 확인",
        "💬 고객센터 상담원 연결"
      ];
    }}
    const row = document.createElement("div");
    row.className = "fresh-chips-row fresh-follow-chips fresh-intake-chips";
    row.innerHTML = chips.map(label =>
      `<button type="button" class="fresh-chip" data-q="${{label.replace(/"/g, "&quot;")}}">${{label}}</button>`
    ).join("");
    messagesContainer.appendChild(row);
    bindFollowChips(row);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }}

  function appendProductCards(cards) {{
    if (!cards || !cards.length) return;
    const wrap = document.createElement("div");
    wrap.className = "fresh-card-carousel-wrap";
    const track = document.createElement("div");
    track.className = "fresh-card-carousel";
    const bagSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8h12l-1 12H7L6 8z"/><path d="M9 8V7a3 3 0 0 1 6 0v1"/></svg>';

    cards.forEach(c => {{
      const detailUrl = c.purchase_url || "";
      const cardEl = document.createElement("div");
      cardEl.className = "fresh-product-card";
      cardEl.setAttribute("role", "link");
      cardEl.tabIndex = detailUrl ? 0 : -1;

      let priceHtml = "";
      if (c.price) {{
        const pct = (c.on_sale && c.discount_percent) ? Math.round(c.discount_percent) : 0;
        const saleBadge = pct > 0
          ? `<span class="sale-badge">${{pct}}%</span>`
          : (c.on_sale ? `<span class="sale-badge">할인</span>` : "");
        const orig = (c.on_sale && c.original_price)
          ? `<span class="price-orig">${{c.original_price.toLocaleString()}}원</span>`
          : "";
        priceHtml = `<div class="price-row">${{saleBadge}}<span class="price">${{c.price.toLocaleString()}}원</span>${{orig}}</div>`;
      }} else if (c.summary) {{
        // No reliable sale price → short features; detail URL still opens the page
        const feat = String(c.summary).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
        priceHtml = `<p class="pc-feat">${{feat}}</p>`;
      }}
      const safeTitle = String(c.title == null ? "" : c.title)
        .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
      const safeImg = String(c.image_url || "").replace(/"/g, "&quot;");
      const imgHtml = c.image_url
        ? `<img src="${{safeImg}}" alt="${{safeTitle}}" loading="lazy" onerror="this.style.visibility='hidden'" />`
        : "";
      const bagHtml = detailUrl
        ? `<button type="button" class="pc-bag" aria-label="구매하기">${{bagSvg}}</button>`
        : "";
      cardEl.innerHTML = `
        <div class="pc-media">${{imgHtml}}${{bagHtml}}</div>
        <div class="pc-meta">
          <p class="pc-title">${{safeTitle}}</p>
          ${{priceHtml}}
        </div>
      `;
      cardEl.addEventListener("click", () => openProductUrl(detailUrl));
      cardEl.addEventListener("keydown", (ev) => {{
        if (ev.key === "Enter" || ev.key === " ") {{
          ev.preventDefault();
          openProductUrl(detailUrl);
        }}
      }});
      const bagBtn = cardEl.querySelector(".pc-bag");
      if (bagBtn) {{
        bagBtn.addEventListener("click", (ev) => {{
          ev.preventDefault();
          ev.stopPropagation();
          openProductUrl(detailUrl);
        }});
      }}
      track.appendChild(cardEl);
    }});

    wrap.appendChild(track);
    if (cards.length > 1) {{
      const prev = document.createElement("button");
      prev.type = "button";
      prev.className = "fresh-carousel-nav prev";
      prev.setAttribute("aria-label", "이전 상품");
      prev.textContent = "‹";
      const next = document.createElement("button");
      next.type = "button";
      next.className = "fresh-carousel-nav next";
      next.setAttribute("aria-label", "다음 상품");
      next.textContent = "›";
      const step = () => Math.max(140, Math.floor(track.clientWidth * 0.85));
      prev.addEventListener("click", () => track.scrollBy({{ left: -step(), behavior: "smooth" }}));
      next.addEventListener("click", () => track.scrollBy({{ left: step(), behavior: "smooth" }}));
      wrap.appendChild(prev);
      wrap.appendChild(next);
    }}
    messagesContainer.appendChild(wrap);
    appendFollowChips(cards);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }}

  // Auto-grow textarea
  userInput.addEventListener("input", () => {{
    userInput.style.height = "55px";
    const newH = Math.min(userInput.scrollHeight, 140);
    userInput.style.height = newH + "px";
  }});

  async function sendMessage() {{
    if (config.isExpired) return;
    const text = userInput.value.trim();
    if (!text) return;
    userInput.value = "";
    userInput.style.height = "55px";
    appendMessage(text, "user");

    const botMsg = appendMessage("답변을 준비 중입니다...", "bot");
    let gotToken = false;
    let hasCards = false;

    try {{
      const response = await fetch(config.apiBase + "/api/chat/stream", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          session_id: sessionId,
          mall_id: config.mallId,
          message: text,
          customer_id: "guest"
        }}),
      }});
      if (!response.ok) {{
        botMsg.innerText = "상담 연결에 실패했습니다. 잠시 후 다시 시도해 주세요.";
        return;
      }}

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullText = "";

      while (true) {{
        const {{ done, value }} = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value);
        const lines = chunk.split("\\n");
        for (const line of lines) {{
          if (line.startsWith("data: ")) {{
            const raw = line.slice(6).trim();
            if (raw === "[DONE]") continue;
            try {{
              const data = JSON.parse(raw);
              if (data.session_id) {{
                sessionId = data.session_id;
                try {{ localStorage.setItem("claim_chat_session_" + config.mallId, sessionId); }} catch (e) {{}}
              }}
              if (data.error) {{
                botMsg.innerText = "잠시 답변이 지연되고 있어요. 다시 한번 보내 주세요.";
                gotToken = true;
                continue;
              }}
              if (data.replace) {{
                fullText = data.replace;
                gotToken = true;
                botMsg.innerHTML = formatBotHtml(fullText);
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
              }} else if (data.token) {{
                if (!gotToken) botMsg.innerHTML = "";
                fullText += data.token;
                gotToken = true;
                botMsg.innerHTML = formatBotHtml(fullText);
                messagesContainer.scrollTop = messagesContainer.scrollHeight;
              }}
              if (data.recommended_products && data.recommended_products.length > 0) {{
                appendProductCards(data.recommended_products);
                hasCards = true;
              }}
            }} catch (e) {{}}
          }}
        }}
      }}
      if (!hasCards && fullText) {{
        appendIntakeChips(fullText);
      }}
      if (!gotToken || !String(fullText || "").trim()) {{
        botMsg.innerText = "맞춤 안내를 위해 피부타입이나 관심 고민을 알려주세요.";
      }}
    }} catch (err) {{
      botMsg.innerText = "연결 오류가 발생했습니다. 다시 시도해 주세요.";
    }}
  }}

  sendBtn.addEventListener("click", sendMessage);
  userInput.addEventListener("keydown", (e) => {{
    if (e.key === "Enter" && !e.shiftKey) {{
      e.preventDefault();
      sendMessage();
    }}
  }});

  if (uploadBtn) {{
    uploadBtn.addEventListener("click", () => {{
      if (!config.isExpired) fileInput.click();
    }});
  }}
  fileInput.addEventListener("change", async (e) => {{
    if (config.isExpired) return;
    const file = e.target.files[0];
    if (!file) return;

    appendMessage("[A/S 사진 제출] " + file.name + " 진단 중...", "user");
    const analyzingMsg = appendMessage("지능형 Vision AI가 고장/손상 상태를 진단하고 있습니다...", "bot");

    try {{
      const claimResp = await fetch(config.apiBase + "/api/claims", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{
          mall_id: config.mallId,
          order_id: "ORD-NORMAL",
          customer_id: "guest",
          claim_type: "as_diagnosis",
          description: "A/S 및 품질 진단 요청",
        }}),
      }});
      if (!claimResp.ok) throw new Error("claim_create_failed");
      const claimData = await claimResp.json();

      const formData = new FormData();
      formData.append("file", file);
      const uploadResp = await fetch(config.apiBase + "/api/claims/" + claimData.claim_id + "/images", {{
        method: "POST",
        body: formData,
      }});
      if (!uploadResp.ok) throw new Error("claim_upload_failed");
      const result = await uploadResp.json();
      analyzingMsg.parentElement.remove();

      appendMessage("**[진단 결과: " + (result.decision || "접수완료") + "]**\n" + (result.customer_message || ""), "bot");
    }} catch (err) {{
      analyzingMsg.innerText = "진단 중 오류가 발생했습니다. 잠시 후 다시 시도해 주세요.";
    }} finally {{
      fileInput.value = "";
    }}
  }});
}})();
"""
    # Real embed loads must be cacheable (80KB per hit is the bandwidth hog);
    # preview_* overrides change the output per query, so keep them uncached.
    has_preview = any(key.startswith("preview_") for key in request.query_params)
    cache_headers = (
        {"Cache-Control": "no-cache, no-store, must-revalidate, max-age=0"}
        if has_preview
        else {
            "Cache-Control": "public, max-age=600, stale-while-revalidate=86400",
            "Vary": "Accept-Encoding",
        }
    )
    return Response(
        content=js_content,
        media_type="application/javascript",
        headers=cache_headers,
    )
