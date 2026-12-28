from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.workflow_runs import WorkflowRun


class WorkflowRunRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_workflow_run(self, workflow_run: WorkflowRun):
        """Create a new workflow run"""
        self.session.add(workflow_run)
        self.session.flush()
        return workflow_run

    def get_workflow_run_by_id(self, workflow_id: int, run_id: int):
        """Get a specific workflow run by its ID"""
        stmt = select(WorkflowRun).where(
            WorkflowRun.workflow_id == workflow_id,
            WorkflowRun.id == run_id
        )
        return self.session.execute(stmt).scalars().first()
