from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO, Optional
import uuid

import aiofiles
from app.config import get_settings
from app.core.exceptions import NeuraDeskException


class StorageBackend(ABC):
    @abstractmethod
    async def save(self, file: BinaryIO, filename: str, content_type: str) -> str:
        """Save file and return storage path."""

    @abstractmethod
    async def get(self, path: str) -> bytes:
        """Retrieve file contents."""

    @abstractmethod
    async def delete(self, path: str) -> None:
        """Delete file."""

    @abstractmethod
    async def exists(self, path: str) -> bool:
        """Check if file exists."""

    @abstractmethod
    async def get_url(self, path: str, expires_in: int = 3600) -> str:
        """Get presigned URL for file access."""


class LocalStorageBackend(StorageBackend):
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _full_path(self, path: str) -> Path:
        return self.base_path / path

    async def save(self, file: BinaryIO, filename: str, content_type: str) -> str:
        ext = Path(filename).suffix
        storage_path = f"{uuid.uuid4()}{ext}"
        full_path = self._full_path(storage_path)
        full_path.parent.mkdir(parents=True, exist_ok=True)

        async with aiofiles.open(full_path, "wb") as f:
            content = file.read() if hasattr(file, "read") else file
            if isinstance(content, bytes):
                await f.write(content)
            else:
                await f.write(content.encode())

        return storage_path

    async def get(self, path: str) -> bytes:
        full_path = self._full_path(path)
        if not full_path.exists():
            raise NeuraDeskException("File not found", "NOT_FOUND", 404)
        async with aiofiles.open(full_path, "rb") as f:
            return await f.read()

    async def delete(self, path: str) -> None:
        full_path = self._full_path(path)
        if full_path.exists():
            full_path.unlink()

    async def exists(self, path: str) -> bool:
        return self._full_path(path).exists()

    async def get_url(self, path: str, expires_in: int = 3600) -> str:
        settings = get_settings()
        return f"{settings.BACKEND_URL}/api/v1/uploads/files/{path}"


class S3StorageBackend(StorageBackend):
    """AWS S3 storage backend — configure via environment variables."""

    def __init__(self, bucket: str, region: str, access_key: str, secret_key: str):
        self.bucket = bucket
        self.region = region
        self._access_key = access_key
        self._secret_key = secret_key

    async def save(self, file: BinaryIO, filename: str, content_type: str) -> str:
        ext = Path(filename).suffix
        storage_path = f"{uuid.uuid4()}{ext}"
        # boto3 integration for production
        raise NotImplementedError("Configure boto3 for S3 in production")

    async def get(self, path: str) -> bytes:
        raise NotImplementedError("Configure boto3 for S3 in production")

    async def delete(self, path: str) -> None:
        raise NotImplementedError("Configure boto3 for S3 in production")

    async def exists(self, path: str) -> bool:
        raise NotImplementedError("Configure boto3 for S3 in production")

    async def get_url(self, path: str, expires_in: int = 3600) -> str:
        raise NotImplementedError("Configure boto3 for S3 in production")


class R2StorageBackend(StorageBackend):
    """Cloudflare R2 storage backend — S3-compatible API."""

    def __init__(self, account_id: str, bucket: str, access_key: str, secret_key: str):
        self.account_id = account_id
        self.bucket = bucket
        self._access_key = access_key
        self._secret_key = secret_key

    async def save(self, file: BinaryIO, filename: str, content_type: str) -> str:
        raise NotImplementedError("Configure boto3 for R2 in production")

    async def get(self, path: str) -> bytes:
        raise NotImplementedError("Configure boto3 for R2 in production")

    async def delete(self, path: str) -> None:
        raise NotImplementedError("Configure boto3 for R2 in production")

    async def exists(self, path: str) -> bool:
        raise NotImplementedError("Configure boto3 for R2 in production")

    async def get_url(self, path: str, expires_in: int = 3600) -> str:
        raise NotImplementedError("Configure boto3 for R2 in production")


def get_storage_backend() -> StorageBackend:
    settings = get_settings()
    if settings.STORAGE_BACKEND == "s3":
        return S3StorageBackend(
            settings.AWS_S3_BUCKET,
            settings.AWS_S3_REGION,
            settings.AWS_ACCESS_KEY_ID,
            settings.AWS_SECRET_ACCESS_KEY,
        )
    elif settings.STORAGE_BACKEND == "r2":
        return R2StorageBackend(
            settings.R2_ACCOUNT_ID,
            settings.R2_BUCKET,
            settings.R2_ACCESS_KEY_ID,
            settings.R2_SECRET_ACCESS_KEY,
        )
    return LocalStorageBackend(settings.LOCAL_STORAGE_PATH)
