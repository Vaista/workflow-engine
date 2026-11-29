from fastapi import APIRouter, status, Depends

from app.provider.auth import require_permission
from app.schemas.users import UserCreate, UserResponse
from app.schemas.auth import CurrentUser
from app.services.user_service import UserService
from app.provider.services import get_user_service


router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
        "/{user_email}", 
        response_model=UserResponse, 
        status_code=status.HTTP_200_OK
)
def get_user(
    user_email: str,
    current_user: CurrentUser = Depends(require_permission("user:read")),
    user_service: UserService = Depends(get_user_service)
):
    user = user_service.get_user_by_email(user_email, current_user)
    return user


@router.post("/",  response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,
    current_user: CurrentUser = Depends(require_permission("user:create")),
    user_service: UserService = Depends(get_user_service)
    ):
    return user_service.create_user(user, current_user)
