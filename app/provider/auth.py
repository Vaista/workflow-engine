from uuid import UUID
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

from app.exceptions.exceptions.auth import UserNotAuthorizedException, UserNotAuthenticatedException
from app.repositories.user_repository import UserRepository
from app.repositories.permissions_repository import PermissionRepository
from app.provider.services import get_user_repository, get_permission_repository
from app.core.security import decode_access_token
from app.core.config import settings
from app.models.user import Users


bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    user_repository: UserRepository = Depends(get_user_repository),
):
    unauthorized = UserNotAuthenticatedException()

    try:
        payload = decode_access_token(
            credentials.credentials,
            settings.JWT_SECRET,
        )

        if payload.get("type") != "access":
            raise unauthorized

        user_id = UUID(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise unauthorized

    user = user_repository.get_by_id(user_id)

    if user is None or not user.is_active:
        raise unauthorized

    return user


def require_permission(permission: str):

    def check_permission(
        current_user: Users = Depends(get_current_user),
        permission_repository: PermissionRepository = Depends(
            get_permission_repository
        ),
    ) -> Users:

        permissions = permission_repository.get_user_permissions(
            current_user.user_id
        )

        if permission not in permissions:
            raise UserNotAuthorizedException()

        return current_user

    return check_permission

def is_platform_admin(
    current_user: Users = Depends(get_current_user),
    permission_repository: PermissionRepository = Depends(get_permission_repository),
) -> Users:

    if not permission_repository.is_plateform_admin(current_user.user_id):
        raise UserNotAuthorizedException()

    return current_user