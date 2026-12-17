from fastapi import HTTPException, UploadFile

ALLOWED_IMAGE_TYPES: dict[str, str] = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_POST_IMAGE_SIZE = 10 * 1024 * 1024
MAX_AVATAR_SIZE = 5 * 1024 * 1024


async def read_and_validate_image(image: UploadFile, max_size: int) -> tuple[bytes, str]:
    if image.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported image format. Allowed: jpeg, png, webp, gif",
        )

    content = await image.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty")
    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"Image size exceeds {max_size // (1024 * 1024)} MB limit",
        )

    return content, ALLOWED_IMAGE_TYPES[image.content_type]
