"""
Authentication and authorization database models
Includes: Users, Roles, Permissions, Audit Logs
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey, Text, JSON, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.utils.database import Base


class User(Base):
    """User account model"""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Admin flag - admins bypass all permission checks
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Account status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Timestamps
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    last_password_change: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    profiles: Mapped[List["UserProfile"]] = relationship(
        "UserProfile",
        foreign_keys="UserProfile.user_id",
        cascade="all, delete-orphan"
    )
    custom_permissions: Mapped[List["UserPermission"]] = relationship(
        "UserPermission", 
        back_populates="user", 
        foreign_keys="UserPermission.user_id",
        cascade="all, delete-orphan"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(
        "AuditLog", 
        back_populates="user", 
        foreign_keys="AuditLog.user_id",
        cascade="all, delete-orphan"
    )
    preferences: Mapped[Optional["UserPreferences"]] = relationship(
        "UserPreferences",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', is_admin={self.is_admin})>"


class Profile(Base):
    """Profile model - Permission templates/presets that can be assigned to users
    Similar to March Networks Command 'Profiles' - bundles of permissions for specific use cases
    Examples: 'Guard Profile', 'Investigator Profile', 'Store Manager Profile'
    """
    __tablename__ = "profiles"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text)
    
    # System/built-in profiles cannot be deleted
    is_system: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Administrator profiles - have elevated privileges and cannot be deleted
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    permissions: Mapped[List["ProfilePermission"]] = relationship("ProfilePermission", back_populates="profile", cascade="all, delete-orphan")
    users: Mapped[List["UserProfile"]] = relationship("UserProfile", back_populates="profile", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Profile(id={self.id}, name='{self.name}')>"


class Permission(Base):
    """Permission model - granular access control"""
    __tablename__ = "permissions"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., 'Verticals', 'Transactions', 'System'
    description: Mapped[Optional[str]] = mapped_column(Text)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    
    # Relationships
    profile_permissions: Mapped[List["ProfilePermission"]] = relationship("ProfilePermission", cascade="all, delete-orphan")
    user_permissions: Mapped[List["UserPermission"]] = relationship("UserPermission", back_populates="permission", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Permission(id={self.id}, name='{self.name}', category='{self.category}')>"


class UserPermission(Base):
    """À la carte permissions for individual users (overrides profile permissions)"""
    __tablename__ = "user_permissions"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    permission_id: Mapped[int] = mapped_column(Integer, ForeignKey("permissions.id"), nullable=False)
    granted: Mapped[bool] = mapped_column(Boolean, nullable=False)  # True = grant, False = revoke
    
    # Who granted this permission
    granted_by: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"))
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="custom_permissions", foreign_keys=[user_id])
    permission: Mapped["Permission"] = relationship("Permission", back_populates="user_permissions")
    
    # Unique constraint to prevent duplicate user-permission assignments
    __table_args__ = (
        UniqueConstraint('user_id', 'permission_id', name='uq_user_permission'),
    )
    
    def __repr__(self):
        return f"<UserPermission(user_id={self.user_id}, permission_id={self.permission_id}, granted={self.granted})>"


class AuditLog(Base):
    """Comprehensive audit trail for all user actions"""
    __tablename__ = "audit_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"), index=True)
    
    # Action details
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # e.g., 'login', 'create_vertical', 'modify_config'
    resource_type: Mapped[Optional[str]] = mapped_column(String(50), index=True)  # e.g., 'vertical', 'user', 'system'
    resource_id: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Change tracking
    old_value: Mapped[Optional[dict]] = mapped_column(JSON)  # Before state
    new_value: Mapped[Optional[dict]] = mapped_column(JSON)  # After state
    
    # Request metadata
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))  # IPv6 max length
    user_agent: Mapped[Optional[str]] = mapped_column(Text)
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="success", nullable=False)  # success, failure, error
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    
    # Timestamp
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False, index=True)
    
    # Relationship
    user: Mapped[Optional["User"]] = relationship("User", back_populates="audit_logs")
    
    # Tamper detection (hash of previous entry for blockchain-like integrity)
    previous_hash: Mapped[Optional[str]] = mapped_column(String(64))
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, user_id={self.user_id}, action='{self.action}', timestamp={self.timestamp})>"


class ProfilePermission(Base):
    """Many-to-many relationship between Profiles and Permissions"""
    __tablename__ = "profile_permissions"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    profile_id: Mapped[int] = mapped_column(Integer, ForeignKey("profiles.id"), nullable=False)
    permission_id: Mapped[int] = mapped_column(Integer, ForeignKey("permissions.id"), nullable=False)
    
    # Relationships
    profile: Mapped["Profile"] = relationship("Profile", back_populates="permissions")
    permission: Mapped["Permission"] = relationship("Permission", overlaps="profile_permissions")
    
    # Unique constraint
    __table_args__ = (
        UniqueConstraint('profile_id', 'permission_id', name='uq_profile_permission'),
    )
    
    def __repr__(self):
        return f"<ProfilePermission(profile_id={self.profile_id}, permission_id={self.permission_id})>"


class UserPreferences(Base):
    """User personal preferences and settings"""
    __tablename__ = "user_preferences"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    
    # Display preferences
    theme: Mapped[str] = mapped_column(String(20), default="auto", nullable=False)  # 'light', 'dark', 'auto'
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)
    date_format: Mapped[str] = mapped_column(String(20), default="MM/DD/YYYY", nullable=False)
    time_format: Mapped[str] = mapped_column(String(10), default="12h", nullable=False)  # '12h' or '24h'
    
    # Dashboard preferences
    dashboard_refresh_rate: Mapped[int] = mapped_column(Integer, default=30, nullable=False)  # seconds
    show_statistics_cards: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    show_recent_activity: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Notification preferences
    email_notifications: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    browser_notifications: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notification_sound: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Table preferences
    default_page_size: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    
    # Advanced preferences (JSON field for extensibility)
    advanced_settings: Mapped[Optional[dict]] = mapped_column(JSON)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationship
    user: Mapped["User"] = relationship("User", back_populates="preferences")
    
    def __repr__(self):
        return f"<UserPreferences(id={self.id}, user_id={self.user_id}, theme='{self.theme}')>"


class UserProfile(Base):
    """Many-to-many relationship between Users and Profiles
    Users can have multiple profiles assigned, inheriting permissions from all
    """
    __tablename__ = "user_profiles"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    profile_id: Mapped[int] = mapped_column(Integer, ForeignKey("profiles.id"), nullable=False)
    
    # Primary profile flag - used for display purposes
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Who assigned this profile
    assigned_by: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"))
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id], overlaps="profiles")
    profile: Mapped["Profile"] = relationship("Profile", back_populates="users")
    
    # Unique constraint
    __table_args__ = (
        UniqueConstraint('user_id', 'profile_id', name='uq_user_profile'),
    )
    
    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id}, profile_id={self.profile_id})>"


# Export all models
__all__ = [
    "User",
    "Profile",
    "Permission",
    "ProfilePermission",
    "UserPermission",
    "UserProfile",
    "AuditLog"
]
