import uuid

from datetime import datetime
from sqlalchemy.orm import Session

from app.models.workflow_runs import WorkflowRun
from app.repositories.workflow_repository import WorkflowRepository, WorkflowRegionRepository
from app.repositories.workflow_run_repository import WorkflowRunRepository
from app.repositories.region_repository import RegionRepository
from app.repositories.workflow_step_repository import WorkflowStepRepository
from app.schemas.workflows import WorkflowCreate, WorkflowFetch, FetchWorkflowResponse, WorkflowStatusUpdate
from app.schemas.auth import CurrentUser
from app.models.workflow import Workflow
from app.exceptions.exceptions.workflows import WorkflowAlreadyExists, WorkflowInactive, WorkflowNotFound, WorkflowRunNotFound, WorkflowStepsMissing


class WorkflowService:
    def __init__(
            self, 
            workflow_repository: WorkflowRepository, 
            region_repository: RegionRepository, 
            workflow_region_repository: WorkflowRegionRepository,
            workflow_step_repository: WorkflowStepRepository,
            workflow_run_repository: WorkflowRunRepository,
            session: Session
        ):
        
        self.workflow_repository = workflow_repository
        self.region_repository = region_repository
        self.workflow_region_repository = workflow_region_repository
        self.workflow_step_repository = workflow_step_repository
        self.workflow_run_repository = workflow_run_repository
        self.session = session

    def create_workflow(self, workflow: WorkflowCreate, current_user: CurrentUser):
        """Create a new workflow"""

        try:
            # Check if the workflow already exists
            existing_workflow = self.workflow_repository.get_workflow_by_name_and_org_unit(workflow.name, current_user.org_unit_id)

            if existing_workflow:
                raise WorkflowAlreadyExists()
            
            # Create a workflow model
            new_workflow = Workflow(
                org_id = current_user.org_id,
                org_unit_id = current_user.org_unit_id,
                name = workflow.name,
                description = workflow.description,
                created_by = current_user.user_id
            )

            # Create the workflow
            created_workflow = self.workflow_repository.create_new_workflow(new_workflow)

            # Add workflow regions
            region_codes = workflow.region_codes
            
            regions = self.region_repository.get_by_codes(region_codes)

            # Create workflow regions
            self.workflow_region_repository.create_workflow_region_mapping(created_workflow, regions)

            self.session.commit()

            self.session.refresh(created_workflow)

            return created_workflow
        
        except Exception:
            self.session.rollback()
            raise


    def update_workflow(self, workflow_id: int, workflow: WorkflowCreate, current_user: CurrentUser):
        """Update an existing workflow"""

        try:
            existing_workflow = self.workflow_repository.get_workflow_by_id(workflow_id, current_user.org_id, current_user.org_unit_id)

            if not existing_workflow:
                raise WorkflowNotFound()

            # Update the workflow details
            existing_workflow.name = workflow.name
            existing_workflow.description = workflow.description
            existing_workflow.updated_by = current_user.user_id

            # Update the workflow
            updated_workflow = self.workflow_repository.update(existing_workflow)

            # Update workflow regions
            region_codes = workflow.region_codes
            
            regions = self.region_repository.get_by_codes(region_codes)

            # Update workflow regions
            self.workflow_region_repository.update_workflow_region_mapping(updated_workflow, regions)

            self.session.commit()

            self.session.refresh(updated_workflow)

            return updated_workflow
        except Exception:
            self.session.rollback()
            raise
    

    def fetch_workflow(self, workflow: WorkflowFetch, current_user: CurrentUser):

        rows = self.workflow_repository.fetch_workflow_by_search_criteria(workflow, current_user)

        return [
            FetchWorkflowResponse(
                id=workflow.id,
                org_id=current_user.org_id,
                org_name=org_name,
                org_unit_id=workflow.org_unit_id,
                org_unit_name=org_unit_name,
                name=workflow.name,
                description=workflow.description,
                is_active=workflow.is_active,
                created_on=workflow.created_on,
                created_by_name=created_by_name,
            )
            for workflow, created_by_name, org_name, org_unit_name in rows
        ]


    def get_workflow_by_id(self, workflow_id: int, current_user: CurrentUser):
        """Get a workflow by its ID"""

        workflow = self.workflow_repository.get_workflow_by_id(workflow_id, current_user.org_id, current_user.org_unit_id)

        if not workflow:
            raise WorkflowNotFound()

        return workflow
    

    def delete_workflow(self, workflow_id: int, current_user: CurrentUser):
        """Delete a workflow by its ID"""

        try:
            workflow = self.workflow_repository.get_workflow_by_id(workflow_id, current_user.org_id, current_user.org_unit_id)

            if not workflow:
                raise WorkflowNotFound()

            self.workflow_repository.delete(workflow_id, current_user.user_id)
            self.session.commit()
            return {"status": "success", "message": f"Workflow with ID {workflow_id} has been deleted."}
        except Exception:
            self.session.rollback()
            raise

    def update_workflow_status(self, workflow_status_update: WorkflowStatusUpdate, current_user: CurrentUser):
        """Update the status of a workflow"""

        try:
            workflow = self.workflow_repository.get_workflow_by_id(workflow_status_update.id, current_user.org_id, current_user.org_unit_id)

            if not workflow:
                raise WorkflowNotFound()

            workflow_steps = self.workflow_step_repository.get_workflow_steps(workflow_status_update.id)

            if len(workflow_steps) == 0 and workflow_status_update.is_active:
                raise WorkflowStepsMissing()

            # Update the workflow status
            workflow.is_active = workflow_status_update.is_active
            workflow.updated_by = current_user.user_id

            updated_workflow = self.workflow_repository.update(workflow)

            self.session.commit()
            self.session.refresh(updated_workflow)

            return updated_workflow
        except Exception:
            self.session.rollback()
            raise


    def create_workflow_run(self, workflow_id: int, current_user: CurrentUser):
        """Create a new workflow run"""

        try:
            workflow = self.workflow_repository.get_workflow_by_id(workflow_id, current_user.org_id, current_user.org_unit_id)

            if not workflow:
                raise WorkflowNotFound()

            if  workflow.is_active == False:
                raise WorkflowInactive()

            # Check if the workflow has no steps
            workflow_steps = self.workflow_step_repository.get_workflow_steps(workflow.id)
            if len(workflow_steps) == 0:
                raise WorkflowStepsMissing()

            # Create a new workflow run
            workflow_run = WorkflowRun(
                        workflow_id=workflow.id,
                        trigger_type='manual',
                        idempotency_key=str(uuid.uuid4()),
                        status="pending",
                        triggered_by_user_id=current_user.user_id,
                        trigger_metadata={"triggered_by": str(current_user.user_id), "triggered_on": str(datetime.now().isoformat())}
            )

            workflow_run = self.workflow_run_repository.create_workflow_run(workflow_run)

            self.session.commit()
            self.session.refresh(workflow_run)

            return workflow_run
        except Exception:
            self.session.rollback()
            raise


    def get_workflow_run(self, workflow_id: int, run_id: int, current_user: CurrentUser):
        """Get a specific workflow run for a given workflow"""

        workflow = self.workflow_repository.get_workflow_by_id(workflow_id, current_user.org_id, current_user.org_unit_id)

        if not workflow:
            raise WorkflowNotFound()

        workflow_run = self.workflow_run_repository.get_workflow_run_by_id(workflow_id, run_id)

        if not workflow_run:
            raise WorkflowRunNotFound()

        return workflow_run # 5051040, 5001