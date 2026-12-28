from fastapi import APIRouter, Depends, status


from app.services.workflow_service import WorkflowService
from app.schemas.workflows import WorkflowResponse, WorkflowCreate, WorkflowFetch, FetchWorkflowResponse, WorkflowStatusUpdate, WorkflowUpdateResponse, WorkflowRunResponse
from app.schemas.auth import CurrentUser
from app.provider.auth import get_current_user, require_permission
from app.provider.services import get_workflow_service


router = APIRouter(prefix="/workflows", tags=["Workflows"])



@router.post(
    "/search",
    status_code=status.HTTP_200_OK,
    response_model=list[FetchWorkflowResponse]
)
def fetch_workflows(
    workflow: WorkflowFetch,
    current_user: CurrentUser = Depends(require_permission("workflow:read")),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    return workflow_service.fetch_workflow(workflow, current_user)


@router.post(
    "/", 
    response_model=WorkflowResponse,
    status_code=status.HTTP_201_CREATED
)
def create_workflow(
    workflow: WorkflowCreate,
    current_user: CurrentUser = Depends(require_permission("workflow:create")),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):

    created_workflow = workflow_service.create_workflow(workflow, current_user)

    return created_workflow


@router.post(
    "/status/update",
    response_model=WorkflowResponse,
    status_code=status.HTTP_200_OK
)
def update_workflow_status(
    workflow_status_update: WorkflowStatusUpdate,
    current_user: CurrentUser = Depends(require_permission("workflow:update")),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    updated_workflow = workflow_service.update_workflow_status(workflow_status_update, current_user)

    return updated_workflow


@router.post(
    "/{workflow_id}/update",
    response_model=WorkflowUpdateResponse,
    status_code=status.HTTP_200_OK
)
def update_workflow(
    workflow_id: int,
    workflow: WorkflowCreate,
    current_user: CurrentUser = Depends(require_permission("workflow:update")),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    updated_workflow = workflow_service.update_workflow(workflow_id, workflow, current_user)

    response = WorkflowUpdateResponse(
        name=updated_workflow.name,
        description=updated_workflow.description,
        is_active=updated_workflow.is_active,
        updated_on=updated_workflow.updated_on,
        region_codes=workflow.region_codes
    )

    return response


@router.delete(
    "/{workflow_id}",
    status_code=status.HTTP_200_OK
)
def delete_workflow(
    workflow_id: int,
    current_user: CurrentUser = Depends(require_permission("workflow:delete")),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    result = workflow_service.delete_workflow(workflow_id, current_user)

    return result


@router.get(
    "/{workflow_id}",
    response_model=WorkflowResponse,
    status_code=status.HTTP_200_OK
)
def get_workflow(
    workflow_id: int,
    current_user: CurrentUser = Depends(require_permission("workflow:read")),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    workflow = workflow_service.get_workflow_by_id(workflow_id, current_user)

    return workflow


@router.post(
    "/{workflow_id}/runs",
    response_model=WorkflowRunResponse,
    status_code=status.HTTP_201_CREATED
)
def create_workflow_run(
    workflow_id: int,
    current_user: CurrentUser = Depends(
        require_permission("workflow:execute")
    ),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    return workflow_service.create_workflow_run(
        workflow_id, current_user
    )


@router.get(
    "/{workflow_id}/runs/{run_id}",
    response_model=WorkflowRunResponse,
    status_code=status.HTTP_200_OK
)
def get_workflow_run(
    workflow_id: int,
    run_id: int,
    current_user: CurrentUser = Depends(
        require_permission("workflow_run:read")
    ),
    workflow_service: WorkflowService = Depends(get_workflow_service)
):
    return workflow_service.get_workflow_run(
        workflow_id, run_id, current_user
    )