import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import ConflictError, UnauthorizedError, ValidationError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.auth import EmailVerification, PasswordReset, Session
from app.models.user import User
from app.models.user_data import UserSettings
from app.repositories.user import RoleRepository, UserRepository

settings = get_settings()


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.role_repo = RoleRepository(session)

    async def register(self, email: str, password: str, full_name: str) -> tuple[User, str]:
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise ConflictError("Email already registered")

        role = await self.role_repo.get_by_name("user")
        if not role:
            raise ValidationError("Default role not configured")

        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role_id=role.id,
        )
        user = await self.user_repo.create(user)

        user_settings = UserSettings(user_id=user.id)
        self.session.add(user_settings)

        token = generate_token()
        verification = EmailVerification(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
        self.session.add(verification)
        await self.session.flush()

        return user, token

    async def login(
        self, email: str, password: str, user_agent: Optional[str] = None, ip: Optional[str] = None
    ) -> tuple[str, str, User]:
        user = await self.user_repo.get_by_email(email)
        if not user or not user.password_hash:
            raise UnauthorizedError("Invalid email or password")
        if not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("Account is deactivated")

        access_token, refresh_token = await self._create_session(user, user_agent, ip)
        return access_token, refresh_token, user

    async def refresh_tokens(self, refresh_token: str) -> tuple[str, str]:
        from sqlalchemy import select

        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedError("Invalid refresh token")

        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedError("Invalid refresh token")

        # The refresh token must correspond to an active, non-expired session.
        old_hash = hash_token(refresh_token)
        stmt = select(Session).where(
            Session.refresh_token_hash == old_hash,
            Session.expires_at > datetime.now(timezone.utc),
        )
        session_row = (await self.session.execute(stmt)).scalar_one_or_none()
        if not session_row:
            raise UnauthorizedError("Session expired or revoked")

        user = await self.user_repo.get_with_role(uuid.UUID(user_id))
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or inactive")

        access_token = create_access_token({"sub": str(user.id)})
        new_refresh = create_refresh_token({"sub": str(user.id)})

        # Rotate: bind the session to the new refresh token and extend expiry.
        session_row.refresh_token_hash = hash_token(new_refresh)
        session_row.expires_at = datetime.now(timezone.utc) + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        await self.session.flush()
        return access_token, new_refresh

    async def logout(self, refresh_token: str) -> None:
        from sqlalchemy import delete

        token_hash = hash_token(refresh_token)
        await self.session.execute(
            delete(Session).where(Session.refresh_token_hash == token_hash)
        )
        await self.session.flush()

    async def forgot_password(self, email: str) -> Optional[str]:
        user = await self.user_repo.get_by_email(email)
        if not user:
            return None

        token = generate_token()
        reset = PasswordReset(
            user_id=user.id,
            token_hash=hash_token(token),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        )
        self.session.add(reset)
        await self.session.flush()
        return token

    async def reset_password(self, token: str, new_password: str) -> None:
        token_hash = hash_token(token)
        from sqlalchemy import select

        stmt = select(PasswordReset).where(
            PasswordReset.token_hash == token_hash,
            PasswordReset.used_at.is_(None),
            PasswordReset.expires_at > datetime.now(timezone.utc),
        )
        result = await self.session.execute(stmt)
        reset = result.scalar_one_or_none()
        if not reset:
            raise ValidationError("Invalid or expired reset token")

        user = await self.user_repo.get_by_id(reset.user_id)
        if not user:
            raise ValidationError("User not found")

        user.password_hash = hash_password(new_password)
        reset.used_at = datetime.now(timezone.utc)
        await self.session.flush()

    async def verify_email(self, token: str) -> None:
        token_hash = hash_token(token)
        from sqlalchemy import select

        stmt = select(EmailVerification).where(
            EmailVerification.token_hash == token_hash,
            EmailVerification.used_at.is_(None),
            EmailVerification.expires_at > datetime.now(timezone.utc),
        )
        result = await self.session.execute(stmt)
        verification = result.scalar_one_or_none()
        if not verification:
            raise ValidationError("Invalid or expired verification token")

        user = await self.user_repo.get_by_id(verification.user_id)
        if user:
            user.is_verified = True
            verification.used_at = datetime.now(timezone.utc)
            await self.session.flush()

    async def oauth_login_or_register(
        self,
        provider: str,
        oauth_id: str,
        email: str,
        full_name: str,
        avatar_url: Optional[str] = None,
        user_agent: Optional[str] = None,
        ip: Optional[str] = None,
    ) -> tuple[str, str, User]:
        user = await self.user_repo.get_by_oauth(provider, oauth_id)
        if not user:
            user = await self.user_repo.get_by_email(email)
            if user:
                user.oauth_provider = provider
                user.oauth_id = oauth_id
                if avatar_url:
                    user.avatar_url = avatar_url
            else:
                role = await self.role_repo.get_by_name("user")
                if not role:
                    raise ValidationError("Default role not configured")
                user = User(
                    email=email,
                    full_name=full_name,
                    avatar_url=avatar_url,
                    role_id=role.id,
                    oauth_provider=provider,
                    oauth_id=oauth_id,
                    is_verified=True,
                )
                user = await self.user_repo.create(user)
                self.session.add(UserSettings(user_id=user.id))

        access_token, refresh_token = await self._create_session(user, user_agent, ip)
        return access_token, refresh_token, user

    async def _create_session(
        self, user: User, user_agent: Optional[str], ip: Optional[str]
    ) -> tuple[str, str]:
        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        session = Session(
            user_id=user.id,
            refresh_token_hash=hash_token(refresh_token),
            user_agent=user_agent,
            ip_address=ip,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )
        self.session.add(session)
        await self.session.flush()
        return access_token, refresh_token
