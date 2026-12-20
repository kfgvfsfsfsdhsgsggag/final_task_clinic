from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    token_hash,
    verify_password,
)
from app.enums import UserRole
from app.exceptions.errors import Conflict, Unauthorized
from app.models import RefreshToken, User
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, users: UserRepository, tokens: RefreshTokenRepository):
        self.users = users
        self.tokens = tokens

    async def register(self, data: UserCreate, role: UserRole = UserRole.USER) -> User:
        if await self.users.by_email(data.email):
            raise Conflict("Email already registered")
        user = User(
            name=data.name,
            email=data.email,
            password_hash=await hash_password(data.password),
            role=role,
        )
        return await self.users.save(user)

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self.users.by_email(data.email)
        if not user or not await verify_password(data.password, user.password_hash):
            raise Unauthorized()
        previous = user.password_hash
        user = await self.users.get(user.id, lock=True)
        if not user or user.password_hash != previous:
            raise Unauthorized()
        return await self.issue(user.id)

    async def issue(self, user_id: int) -> TokenResponse:
        token = token_urlsafe(48)
        await self.tokens.save(
            RefreshToken(
                user_id=user_id,
                token_hash=token_hash(token),
                expires_at=datetime.now(UTC) + timedelta(days=7),
            )
        )
        return TokenResponse(access_token=create_access_token(user_id), refresh_token=token)

    async def refresh(self, token: str) -> TokenResponse:
        digest = token_hash(token)
        owner = await self.tokens.owner(digest)
        if not owner or not await self.users.get(owner, lock=True):
            raise Unauthorized()
        current = await self.tokens.consume(digest)
        if not current or current.expires_at <= datetime.now(UTC):
            raise Unauthorized()
        return await self.issue(owner)

    async def logout(self, token: str) -> None:
        if not await self.tokens.consume(token_hash(token)):
            raise Unauthorized()

    async def current_user(self, token: str) -> User:
        user = await self.users.get(decode_access_token(token))
        if not user:
            raise Unauthorized()
        return user
