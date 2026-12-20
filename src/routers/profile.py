from fastapi import APIRouter, UploadFile

from dependencies.auth import CurrentUserDep
from schemas.user import UpdateProfileScheme, UserMeScheme
from services.auth import AuthServiceDep

router = APIRouter(
    prefix="/profile",
    tags=["Profile"],
)


@router.get("", response_model=UserMeScheme, summary="Get current user profile")
async def get_profile(current_user: CurrentUserDep, service: AuthServiceDep):
    return service.get_me(current_user)


@router.patch("", response_model=UserMeScheme, summary="Update profile")
async def update_profile(
    data: UpdateProfileScheme,
    current_user: CurrentUserDep,
    service: AuthServiceDep,
):
    return await service.update_profile(current_user, data)


@router.patch("/avatar", response_model=UserMeScheme, summary="Upload or update avatar")
async def update_avatar(
    avatar: UploadFile,
    current_user: CurrentUserDep,
    service: AuthServiceDep,
):
    return await service.update_avatar(current_user, avatar)


@router.delete("/avatar", response_model=UserMeScheme, summary="Delete avatar")
async def delete_avatar(current_user: CurrentUserDep, service: AuthServiceDep):
    return await service.delete_avatar(current_user)
