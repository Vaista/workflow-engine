from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.workflow_runs import WorkflowRun


class WorkflowRunRepository:
    def __init__(self, session: Session):
        self.session = session

    def create_workflow_run(self, workflow_run: WorkflowRun):

        self.session.add(workflow_run)
        self.session.flush()
        return workflow_run
