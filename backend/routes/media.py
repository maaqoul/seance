import uuid

import boto3
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from core.auth import get_current_user
from core.config import settings
from models.user import User

router = APIRouter()


class UploadURLResponse(BaseModel):
    upload_url: str
    public_url: str
    key: str


@router.post("/upload-url", response_model=UploadURLResponse)
async def get_upload_url(
    content_type: str = "image/jpeg",
    current_user: User = Depends(get_current_user),
):
    key = f"sightings/{current_user.id}/{uuid.uuid4()}"

    s3_kwargs = dict(
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        region_name=settings.S3_REGION,
    )
    if settings.S3_ENDPOINT_URL:
        s3_kwargs["endpoint_url"] = settings.S3_ENDPOINT_URL

    s3 = boto3.client("s3", **s3_kwargs)
    upload_url = s3.generate_presigned_url(
        "put_object",
        Params={"Bucket": settings.S3_BUCKET, "Key": key, "ContentType": content_type},
        ExpiresIn=300,
    )

    base = settings.S3_ENDPOINT_URL or f"https://s3.{settings.S3_REGION}.amazonaws.com"
    public_url = f"{base}/{settings.S3_BUCKET}/{key}"

    return UploadURLResponse(upload_url=upload_url, public_url=public_url, key=key)
