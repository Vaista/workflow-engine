from sqlalchemy.orm import Session
from fastapi import Depends

from app.repositories.organization_repository import OrganizationRepository
from app.repositories.workflow_repository import WorkflowRepository, WorkflowRegionRepository
from app.repositories.workflow_run_repository import WorkflowRunRepository
from app.repositories.workflow_step_repository import WorkflowStepRepository
from app.repositories.region_repository import RegionRepository
from app.repositories.user_repository import UserRepository
from app.repositories.permissions_repository import PermissionRepository
from app.services.auth_service import AuthService
from app.services.organization_service import OrganizationService
from app.services.user_service import UserService
from app.services.workflow_service import WorkflowService
from app.services.workflow_step_service import WorkflowStepService
from app.services.region_service import RegionService
from app.api.deps import get_db


def get_auth_service(
    session: Session = Depends(get_db),
) -> "AuthService":
    user_repository = UserRepository(session)
    return AuthService(user_repository=user_repository)


def get_permission_repository(
    session: Session = Depends(get_db),
) -> PermissionRepository:
    return PermissionRepository(session)


def get_workflow_service(
    session: Session = Depends(get_db),
) -> WorkflowService:
    workflow_repository = WorkflowRepository(session)
    workflow_region_repository = WorkflowRegionRepository(session)
    workflow_step_repository = WorkflowStepRepository(session)
    workflow_run_repository = WorkflowRunRepository(session)
    region_repository = RegionRepository(session)

    return WorkflowService(
        workflow_repository=workflow_repository,
        workflow_region_repository=workflow_region_repository,
        workflow_step_repository=workflow_step_repository,
        workflow_run_repository=workflow_run_repository,
        region_repository=region_repository,
        session=session,
    )


def get_workflow_step_service(
    session: Session = Depends(get_db),
) -> WorkflowStepService:
    workflow_repository = WorkflowRepository(session)
    workflow_step_repository = WorkflowStepRepository(session)

    return WorkflowStepService(
        workflow_repository=workflow_repository,
        workflow_step_repository=workflow_step_repository,
        session=session
    )


def get_region_service(
    session: Session = Depends(get_db),
) -> RegionService:
    region_repository = RegionRepository(session)
    return RegionService(
        region_repository=region_repository,
        session=session
    )


def get_organization_service(
    session: Session = Depends(get_db),
) -> "OrganizationService":
    organization_repository = OrganizationRepository(session)
    region_repository = RegionRepository(session)
    return OrganizationService(
        organization_repository=organization_repository,
        region_repository=region_repository,
        session=session
    )


def get_user_service(
    session: Session = Depends(get_db),
) -> "UserService":
    user_repository = UserRepository(session)
    organization_repository = OrganizationRepository(session)
    return UserService(
        user_repository=user_repository,
        organization_repository=organization_repository,
        session=session
    )


def get_user_repository(
    session: Session = Depends(get_db),
) -> "UserRepository":
    return UserRepository(session)