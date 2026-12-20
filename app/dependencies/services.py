from fastapi import Depends, Request

from app.adapters.s3 import S3Adapter
from app.dependencies import repositories as repos
from app.services.auth import AuthService


async def get_storage(request: Request):
    storage = S3Adapter(*request.app.state.s3)
    try:
        yield storage
    except Exception:
        if storage.created_key:
            await storage.delete(storage.created_key)
        raise
    else:
        if storage.replaced_key:
            await storage.delete(storage.replaced_key)


def get_auth_service(
    user=Depends(repos.get_user_repository),
    refresh_token=Depends(repos.get_refresh_token_repository),
) -> AuthService:
    return AuthService(user, refresh_token)
