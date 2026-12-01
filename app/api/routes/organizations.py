from fastapi import APIRouter, Depends, status

from app.provider.auth import get_current_user, is_platform_admin, require_permission
from app.provider.services import get_organization_service
from app.schemas.auth import CurrentUser
from app.services.organization_service import OrganizationService
from app.schemas.organizations import OrganizationResponse, OrganizationCreate, OrganizationUnitCreate



organizations_router = APIRouter(prefix="/organizations", tags=["Organizations"])


@organizations_router.get(
        "/",
         response_model=OrganizationResponse,
         status_code=status.HTTP_200_OK
        )
def get_organization(
    current_user: CurrentUser = Depends(require_permission("organization:read")),
    organization_service: OrganizationService = Depends(get_organization_service)
    ):
    return organization_service.get_organization(current_user.org_id)


@organizations_router.get(
        "/{organization_id}",
         response_model=OrganizationResponse,
         status_code=status.HTTP_200_OK
        )
def get_organization(
    organization_id: int,
    current_user: CurrentUser = Depends(is_platform_admin),
    organization_service: OrganizationService = Depends(get_organization_service)
    ):
    return organization_service.get_organization(organization_id)


@organizations_router.post(
        "/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED
        )
def create_organization(
    organization: OrganizationCreate,
    current_user: CurrentUser = Depends(is_platform_admin),
    organization_service: OrganizationService = Depends(get_organization_service)
    ):
    return organization_service.create_organization(organization)


@organizations_router.post(
        "/{organization_id}/units", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED
        )
def create_organization_unit(
    organization_id: int,
    unit: OrganizationUnitCreate,
    current_user: CurrentUser = Depends(require_permission("organization_unit:create")),
    organization_service: OrganizationService = Depends(get_organization_service)
    ):
    return organization_service.create_organization_unit(organization_id, unit)