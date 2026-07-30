"""
설정 라우터 - 사용자 설정, 레이아웃, API 키 관리
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.schemas.settings import UserSettingsUpdate, UserSettingsResponse

router = APIRouter(prefix="/api/settings", tags=["설정"])


@router.get("", response_model=UserSettingsResponse)
async def get_settings(db: AsyncSession = Depends(get_db)):
    """사용자 설정 조회"""
    # TODO: 현재 사용자 기반 (인증 연동 후)
    result = await db.execute(select(User).where(User.id == 1))
    user = result.scalar_one_or_none()

    if not user:
        return UserSettingsResponse(
            display_name=None,
            theme="dark",
            language="ko",
            default_currency="USD",
        )

    user_settings = user.settings or {}
    api_keys = user_settings.get("api_keys", {})

    return UserSettingsResponse(
        display_name=user.display_name,
        theme=user_settings.get("theme", "dark"),
        language=user_settings.get("language", "ko"),
        default_currency=user_settings.get("default_currency", "USD"),
        layout_config=user_settings.get("layout_config"),
        has_api_keys={k: bool(v) for k, v in api_keys.items()},
        notification_settings=user_settings.get("notification_settings", {}),
    )


@router.put("", response_model=UserSettingsResponse)
async def update_settings(request: UserSettingsUpdate, db: AsyncSession = Depends(get_db)):
    """사용자 설정 업데이트"""
    # TODO: 현재 사용자 기반 (인증 연동 후)
    result = await db.execute(select(User).where(User.id == 1))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")

    current_settings = user.settings or {}

    if request.display_name is not None:
        user.display_name = request.display_name
    if request.theme is not None:
        current_settings["theme"] = request.theme
    if request.language is not None:
        current_settings["language"] = request.language
    if request.default_currency is not None:
        current_settings["default_currency"] = request.default_currency
    if request.layout_config is not None:
        current_settings["layout_config"] = request.layout_config
    if request.api_keys is not None:
        # API 키는 암호화하여 저장 (실제 구현에서는 암호화 필요)
        current_settings["api_keys"] = request.api_keys
    if request.notification_settings is not None:
        current_settings["notification_settings"] = request.notification_settings

    user.settings = current_settings
    await db.flush()
    await db.refresh(user)

    api_keys = current_settings.get("api_keys", {})
    return UserSettingsResponse(
        display_name=user.display_name,
        theme=current_settings.get("theme", "dark"),
        language=current_settings.get("language", "ko"),
        default_currency=current_settings.get("default_currency", "USD"),
        layout_config=current_settings.get("layout_config"),
        has_api_keys={k: bool(v) for k, v in api_keys.items()},
        notification_settings=current_settings.get("notification_settings", {}),
    )
