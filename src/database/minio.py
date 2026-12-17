import asyncio
import io
import json
import os
import uuid
from datetime import timedelta
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from minio import Minio
from minio.error import S3Error

load_dotenv()


class MinioStorage:
    def __init__(self) -> None:
        self.endpoint = os.getenv("MINIO_ENDPOINT", "localhost:9000")
        self.access_key = os.getenv("MINIO_ACCESS_KEY")
        self.secret_key = os.getenv("MINIO_SECRET_KEY")
        self.bucket = os.getenv("MINIO_BUCKET", "posts")
        self.secure = os.getenv("MINIO_SECURE", "false").lower() == "true"
        self.public_url = os.getenv("MINIO_PUBLIC_URL", "http://localhost:9000")
        self.use_presigned = os.getenv("MINIO_USE_PRESIGNED", "false").lower() == "true"
        self._bucket_ready = False

        self.client = Minio(
            self.endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.secure,
        )

    def _ensure_bucket_sync(self) -> None:
        if self._bucket_ready:
            return
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)
            if not self.use_presigned:
                policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Principal": {"AWS": ["*"]},
                            "Action": ["s3:GetObject"],
                            "Resource": [f"arn:aws:s3:::{self.bucket}/*"],
                        }
                    ],
                }
                self.client.set_bucket_policy(self.bucket, json.dumps(policy))
        self._bucket_ready = True

    def _upload_sync(self, object_key: str, data: bytes, content_type: str) -> None:
        self._ensure_bucket_sync()
        self.client.put_object(
            self.bucket,
            object_key,
            io.BytesIO(data),
            length=len(data),
            content_type=content_type,
        )

    def _delete_sync(self, object_key: str) -> None:
        try:
            self.client.remove_object(self.bucket, object_key)
        except S3Error as exc:
            if exc.code not in {"NoSuchKey", "NoSuchBucket"}:
                raise

    async def upload_image(
        self,
        data: bytes,
        content_type: str,
        extension: str,
        folder: str = "posts",
    ) -> str:
        object_key = f"{folder}/{uuid.uuid4()}{extension}"
        await asyncio.to_thread(self._upload_sync, object_key, data, content_type)
        return object_key

    async def delete_image(self, object_key: str) -> None:
        await asyncio.to_thread(self._delete_sync, object_key)

    def get_image_url(self, object_key: str) -> str:
        if self.use_presigned:
            return self.client.presigned_get_object(
                self.bucket,
                object_key,
                expires=timedelta(hours=1),
            )
        return f"{self.public_url.rstrip('/')}/{self.bucket}/{object_key}"


minio_storage = MinioStorage()


async def get_storage() -> MinioStorage:
    return minio_storage


StorageDep = Annotated[MinioStorage, Depends(get_storage)]
