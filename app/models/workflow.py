from app.db.base import Base
from datetime import datetime
from uuid import UUID
from typing import Optional
from sqlalchemy import CheckConstraint, String, Integer, JSON, ForeignKey, func, DateTime, sql, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


class Workflow(Base):
    __tablename__ = "workflows"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.org_id"))
    org_unit_id: Mapped[int] = mapped_column(ForeignKey("organization_units.org_unit_id"))
    name: Mapped[str] = mapped_column(String(30), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(server_default=sql.expression.false())
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.user_id"))
    created_on: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.user_id"))
    updated_on: Mapped[datetime | None] = mapped_column(DateTime, onupdate=func.now())
    is_deleted: Mapped[bool] = mapped_column(server_default=sql.expression.false())
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.user_id"))

    steps: Mapped[list["WorkflowStep"]] = relationship(back_populates="workflow", order_by="WorkflowStep.step_number")
    regions: Mapped[list["WorkflowRegion"]] = relationship(back_populates="workflow")


class WorkflowRegion(Base):
    __tablename__ = "workflow_regions"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    region_id: Mapped[int] = mapped_column(ForeignKey("regions.region_id"))

    workflow: Mapped["Workflow"] = relationship(back_populates="regions")
    region: Mapped["Regions"] = relationship(back_populates="workflow_regions")

    __table_args__ = (
            UniqueConstraint(
                "workflow_id",
                "region_id",
                name="uq_workflow_region_ids",
            ),
        )


class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    __table_args__ = (
        CheckConstraint("step_number > 0", name="ck_workflow_steps_step_number_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    step_number: Mapped[int] = mapped_column(Integer, nullable=False)
    step_name: Mapped[str] = mapped_column(String(30), nullable=False)
    step_description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    step_config: Mapped[dict] = mapped_column(JSON)

    workflow: Mapped["Workflow"] = relationship(back_populates="steps")

    __table_args__ = (
        UniqueConstraint(
            "workflow_id",
            "step_number",
            name="uq_workflow_step_number",
        ),
    )


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    idempotency_key: Mapped[str] = mapped_column(String, unique=True)
    status: Mapped[str] = mapped_column(String(20))
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    trigger_type: Mapped[str | None] = mapped_column(String(50))
    triggered_by_user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.user_id"))
    trigger_metadata: Mapped[dict | None] = mapped_column(JSON)


class WorkflowLog(Base):
    __tablename__ = "workflow_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_run_id: Mapped[int] = mapped_column(ForeignKey("workflow_runs.id"))
    workflow_step_id: Mapped[int] = mapped_column(ForeignKey("workflow_steps.id"))
    status: Mapped[str] = mapped_column(String(10))
    log: Mapped[str | None] = mapped_column(String)
    execution_timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())