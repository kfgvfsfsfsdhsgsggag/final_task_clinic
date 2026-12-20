import logging
from contextlib import AsyncExitStack, asynccontextmanager
from uuid import uuid4

import aioboto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings
from app.exceptions.errors import StorageError

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def storage_clients():
    session = aioboto3.Session(
        aws_access_key_id=settings.minio_root_user,
        aws_secret_access_key=settings.minio_root_password,
        region_name="us-east-1",
    )
    config = Config(
        signature_version="s3v4",
        s3={"addressing_style": "path"},
        connect_timeout=3,
        read_timeout=8,
        retries={"max_attempts": 2},
    )
    async with AsyncExitStack() as stack:
        internal = await stack.enter_async_context(
            session.client("s3", endpoint_url="http://minio:9000", config=config)
        )
        public = await stack.enter_async_context(
            session.client("s3", endpoint_url=settings.s3_public_url, config=config)
        )
        try:
            await internal.head_bucket(Bucket=settings.s3_bucket)
        except ClientError as exc:
            if exc.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
                raise
            await internal.create_bucket(Bucket=settings.s3_bucket)
        yield internal, public


class S3Adapter:
    def __init__(self, client, signer):
        self.client = client
        self.signer = signer
        self.created_key = None
        self.replaced_key = None

    async def upload(
        self,
        content: bytes,
    ) -> str:
        key = f"labs/{uuid4()}.pdf"
        try:
            await self.client.put_object(
                Bucket=settings.s3_bucket, Key=key, Body=content, ContentType="application/pdf"
            )
        except (ClientError, BotoCoreError) as exc:
            raise StorageError() from exc
        self.created_key = key
        return key

    async def delete(self, key: str) -> None:
        try:
            await self.client.delete_object(Bucket=settings.s3_bucket, Key=key)
        except (ClientError, BotoCoreError):
            logger.warning("Failed to remove result %s", key)

    async def get_url(self, key: str) -> str:
        return await self.signer.generate_presigned_url(
            "get_object", Params={"Bucket": settings.s3_bucket, "Key": key}, ExpiresIn=900
        )
