from fastapi import APIRouter, Depends, status

from app.provider.auth import is_platform_admin
from app.schemas.auth import CurrentUser
from app.schemas.region import RegionResponse
from app.services.region_service import RegionService
from app.provider.services import get_region_service


regions_router = APIRouter(prefix="/regions", tags=["Regions"])


@regions_router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=list[RegionResponse]
)
def get_regions(
    current_user: CurrentUser = Depends(is_platform_admin),
    region_service: RegionService = Depends(get_region_service)
):
    """
    Get all regions.
    """
    return region_service.get_all_regions(current_user)
