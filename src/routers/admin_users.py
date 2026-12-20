from fastapi import APIRouter

from dependencies.auth import AdminUserDep
from services.auth import AuthServiceDep

router = APIRouter(
    prefix="/admin/users",
    tags=["Admin Users"],
)


@router.delete("/{user_id}", summary="Delete user (admin)")
async def delete_user(
    user_id: int,
    admin_user: AdminUserDep,
    service: AuthServiceDep,
):
    return await service.delete_user_by_admin(user_id, admin_user)
