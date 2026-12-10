from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Protocol

import boto3
from botocore.config import Config

from app.core.config import Settings
from app.core.logging import logger


class EphemeralStorage(Protocol):
    async def put_bytes(self, key: str, data: bytes, content_type: str, expires_at: datetime) -> None: ...
    async def delete_object(self, key: str) -> bool: ...


class S3EphemeralStorage:
    """S3-compatible encrypted object storage with short-lived expiry metadata."""

    def __init__(self, settings: Settings):
        self.bucket = settings.s3_bucket
        client_config = (
            Config(s3={"addressing_style": "path"})
            if settings.s3_endpoint_url
            else None
        )
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url or None,
            region_name=settings.s3_region,
            aws_access_key_id=settings.s3_access_key_id,
            aws_secret_access_key=settings.s3_secret_access_key,
            config=client_config,
        )

    def ensure_lifecycle_rule(self, days: int = 1) -> None:
        """Apply a best-effort 24h (1-day) S3 bucket lifecycle auto-expiry rule."""
        try:
            self.client.put_bucket_lifecycle_configuration(
                Bucket=self.bucket,
                LifecycleConfiguration={
                    "Rules": [
                        {
                            "ID": "lablens-auto-expire-uploads",
                            "Status": "Enabled",
                            "Filter": {"Prefix": "ephemeral/"},
                            "Expiration": {"Days": max(1, days)},
                        }
                    ]
                },
            )
        except Exception as exc:
            logger.info("Lifecycle rule setup skipped (%s)", type(exc).__name__)

    async def put_bytes(
        self, key: str, data: bytes, content_type: str, expires_at: datetime
    ) -> None:
        kwargs: dict = {
            "Bucket": self.bucket,
            "Key": key,
            "Body": data,
            "ContentType": content_type,
            "Metadata": {"auto-purge-at": expires_at.isoformat()},
        }
        # ServerSideEncryption AES256 and Expires are guaranteed on AWS S3
        if not self.client.meta.endpoint_url or "amazonaws.com" in self.client.meta.endpoint_url:
            kwargs["ServerSideEncryption"] = "AES256"
            kwargs["Expires"] = expires_at
        self.client.put_object(**kwargs)

    async def delete_object(self, key: str) -> bool:
        if not key:
            return True
        self.client.delete_object(Bucket=self.bucket, Key=key)
        return True


class LocalEphemeralStorage:
    """Local ephemeral storage directory for development without an S3 bucket."""

    def __init__(self, base_dir: str):
        self.base_path = Path(base_dir).resolve()
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, key: str) -> Path:
        safe_name = key.replace("/", "_").replace("..", "_")
        return self.base_path / safe_name

    async def put_bytes(
        self, key: str, data: bytes, content_type: str, expires_at: datetime
    ) -> None:
        target = self._safe_path(key)
        target.write_bytes(data)

    async def delete_object(self, key: str) -> bool:
        if not key:
            return True
        target = self._safe_path(key)
        if target.exists():
            # Overwrite before unlinking for ephemeral hygiene
            size = target.stat().st_size
            target.write_bytes(b"\x00" * min(size, 4096))
            target.unlink(missing_ok=True)
        return True

    def purge_older_than(self, hours: int) -> int:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        removed = 0
        for p in self.base_path.iterdir():
            if p.is_file():
                mtime = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc)
                if mtime < cutoff:
                    p.unlink(missing_ok=True)
                    removed += 1
        return removed


def build_storage(settings: Settings) -> EphemeralStorage:
    if settings.storage_backend == "s3":
        store = S3EphemeralStorage(settings)
        store.ensure_lifecycle_rule(days=max(1, settings.auto_purge_hours // 24))
        return store
    return LocalEphemeralStorage(settings.local_upload_dir)
