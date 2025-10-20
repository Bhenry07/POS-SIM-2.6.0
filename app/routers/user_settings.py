"""
User Settings API Router
Personal preferences and user customization settings
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.utils.database import get_db
from app.models.auth import User, UserPreferences
from app.utils.auth import get_current_user

router = APIRouter(prefix="/api/user-settings", tags=["user-settings"])


# Schemas
class UserPreferencesResponse(BaseModel):
    # Display preferences
    theme: str
    language: str
    timezone: str
    date_format: str
    time_format: str
    
    # Dashboard preferences
    dashboard_refresh_rate: int
    show_statistics_cards: bool
    show_recent_activity: bool
    
    # Notification preferences
    email_notifications: bool
    browser_notifications: bool
    notification_sound: bool
    
    # Table preferences
    default_page_size: int
    
    # Advanced preferences
    advanced_settings: Optional[dict] = None

    class Config:
        from_attributes = True


class UserPreferencesUpdate(BaseModel):
    # Display preferences
    theme: Optional[str] = None
    language: Optional[str] = None
    timezone: Optional[str] = None
    date_format: Optional[str] = None
    time_format: Optional[str] = None
    
    # Dashboard preferences
    dashboard_refresh_rate: Optional[int] = None
    show_statistics_cards: Optional[bool] = None
    show_recent_activity: Optional[bool] = None
    
    # Notification preferences
    email_notifications: Optional[bool] = None
    browser_notifications: Optional[bool] = None
    notification_sound: Optional[bool] = None
    
    # Table preferences
    default_page_size: Optional[int] = None
    
    # Advanced preferences
    advanced_settings: Optional[dict] = None


@router.get("/preferences", response_model=UserPreferencesResponse)
async def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's preferences"""
    
    # Get or create user preferences
    result = await db.execute(
        select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    )
    preferences = result.scalar_one_or_none()
    
    if not preferences:
        # Create default preferences
        preferences = UserPreferences(
            user_id=current_user.id,
            theme="auto",
            language="en",
            timezone="UTC",
            date_format="MM/DD/YYYY",
            time_format="12h",
            dashboard_refresh_rate=30,
            show_statistics_cards=True,
            show_recent_activity=True,
            email_notifications=True,
            browser_notifications=False,
            notification_sound=True,
            default_page_size=50
        )
        db.add(preferences)
        await db.commit()
        await db.refresh(preferences)
    
    return UserPreferencesResponse.model_validate(preferences)


@router.put("/preferences", response_model=UserPreferencesResponse)
async def update_user_preferences(
    updates: UserPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user's preferences"""
    
    # Get existing preferences
    result = await db.execute(
        select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    )
    preferences = result.scalar_one_or_none()
    
    if not preferences:
        # Create new preferences with defaults
        preferences = UserPreferences(
            user_id=current_user.id,
            theme="auto",
            language="en",
            timezone="UTC",
            date_format="MM/DD/YYYY",
            time_format="12h",
            dashboard_refresh_rate=30,
            show_statistics_cards=True,
            show_recent_activity=True,
            email_notifications=True,
            browser_notifications=False,
            notification_sound=True,
            default_page_size=50
        )
        db.add(preferences)
    
    # Update provided fields
    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(preferences, field):
            setattr(preferences, field, value)
    
    await db.commit()
    await db.refresh(preferences)
    
    return UserPreferencesResponse.model_validate(preferences)


@router.post("/preferences/reset")
async def reset_user_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Reset user preferences to defaults"""
    
    # Get existing preferences
    result = await db.execute(
        select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    )
    preferences = result.scalar_one_or_none()
    
    if preferences:
        # Reset to defaults
        preferences.theme = "auto"
        preferences.language = "en"
        preferences.timezone = "UTC"
        preferences.date_format = "MM/DD/YYYY"
        preferences.time_format = "12h"
        preferences.dashboard_refresh_rate = 30
        preferences.show_statistics_cards = True
        preferences.show_recent_activity = True
        preferences.email_notifications = True
        preferences.browser_notifications = False
        preferences.notification_sound = True
        preferences.default_page_size = 50
        preferences.advanced_settings = None
        
        await db.commit()
        await db.refresh(preferences)
    else:
        # Create default preferences
        preferences = UserPreferences(
            user_id=current_user.id,
            theme="auto",
            language="en",
            timezone="UTC",
            date_format="MM/DD/YYYY",
            time_format="12h",
            dashboard_refresh_rate=30,
            show_statistics_cards=True,
            show_recent_activity=True,
            email_notifications=True,
            browser_notifications=False,
            notification_sound=True,
            default_page_size=50
        )
        db.add(preferences)
        await db.commit()
        await db.refresh(preferences)
    
    return {"message": "Preferences reset to defaults", "success": True}


@router.get("/available-options")
async def get_available_options():
    """Get available options for dropdowns and selects"""
    
    return {
        "themes": [
            {"value": "auto", "label": "Auto (System)"},
            {"value": "light", "label": "Light Mode"},
            {"value": "dark", "label": "Dark Mode"}
        ],
        "languages": [
            {"value": "en", "label": "English"},
            {"value": "es", "label": "Spanish"},
            {"value": "fr", "label": "French"}
        ],
        "timezones": [
            {"value": "UTC", "label": "UTC"},
            {"value": "America/New_York", "label": "Eastern Time"},
            {"value": "America/Chicago", "label": "Central Time"},
            {"value": "America/Denver", "label": "Mountain Time"},
            {"value": "America/Los_Angeles", "label": "Pacific Time"}
        ],
        "date_formats": [
            {"value": "MM/DD/YYYY", "label": "MM/DD/YYYY"},
            {"value": "DD/MM/YYYY", "label": "DD/MM/YYYY"},
            {"value": "YYYY-MM-DD", "label": "YYYY-MM-DD"}
        ],
        "time_formats": [
            {"value": "12h", "label": "12 Hour (AM/PM)"},
            {"value": "24h", "label": "24 Hour"}
        ],
        "page_sizes": [
            {"value": 25, "label": "25 per page"},
            {"value": 50, "label": "50 per page"},
            {"value": 100, "label": "100 per page"},
            {"value": 200, "label": "200 per page"}
        ],
        "refresh_rates": [
            {"value": 15, "label": "15 seconds"},
            {"value": 30, "label": "30 seconds"},
            {"value": 60, "label": "1 minute"},
            {"value": 300, "label": "5 minutes"}
        ]
    }