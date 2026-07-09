import uuid
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    refresh_token_expires_at,
    verify_password,
)
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest
from app.schemas.user import UserResponse


class AuthError(Exception):
    """Raised when authentication or registration fails."""


@dataclass
class AuthTokens:
    access_token: str
    refresh_token: str
    user: UserResponse


class AuthService:
    def __init__(self, db: Session) -> None:
        self.users = UserRepository(db)
        self.refresh_tokens = RefreshTokenRepository(db)

    def register(self, payload: RegisterRequest) -> UserResponse:
        if self.users.get_by_email(payload.email):
            raise AuthError("Email already registered")

        user = self.users.create(
            email=payload.email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
        )
        return UserResponse.model_validate(user)

    def login(self, payload: LoginRequest) -> AuthTokens:
        user = self.users.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise AuthError("Invalid email or password")

        access_token = create_access_token(user.id)
        refresh_token = generate_refresh_token()
        self.refresh_tokens.create(
            user_id=user.id,
            token_hash=hash_refresh_token(refresh_token),
            expires_at=refresh_token_expires_at(),
        )

        return AuthTokens(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserResponse.model_validate(user),
        )

    def refresh(self, refresh_token: str) -> AuthTokens:
        stored_token = self.refresh_tokens.get_valid_by_hash(hash_refresh_token(refresh_token))
        if stored_token is None:
            raise AuthError("Invalid or expired refresh token")

        user = self.users.get_by_id(stored_token.user_id)
        if user is None:
            raise AuthError("Invalid or expired refresh token")

        # Rotate refresh token on each use to limit replay window.
        self.refresh_tokens.revoke(stored_token)

        new_refresh_token = generate_refresh_token()
        self.refresh_tokens.create(
            user_id=user.id,
            token_hash=hash_refresh_token(new_refresh_token),
            expires_at=refresh_token_expires_at(),
        )

        return AuthTokens(
            access_token=create_access_token(user.id),
            refresh_token=new_refresh_token,
            user=UserResponse.model_validate(user),
        )

    def get_current_user(self, user_id: uuid.UUID) -> UserResponse:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise AuthError("User not found")
        return UserResponse.model_validate(user)

    def logout(self, refresh_token: str) -> None:
        stored_token = self.refresh_tokens.get_valid_by_hash(hash_refresh_token(refresh_token))
        if stored_token is not None:
            self.refresh_tokens.revoke(stored_token)
