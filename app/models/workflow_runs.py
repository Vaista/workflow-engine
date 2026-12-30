from typing import Any

from app.db.base import Base
from datetime import datetime
from uuid import UUID
from enum import Enum as PythonEnum
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    Text,
    DateTime,
    UniqueConstraint,
    Index,
    func
)


class WorkflowStepRun(Base):
    __tablename__ = "workflow_step_runs"

    id: Mapped[int] = mapped_column(primary_key=True)

    workflow_run_id: Mapped[int] = mapped_column(
        ForeignKey("workflow_runs.id"),
        nullable=False
    )

    workflow_step_id: Mapped[int] = mapped_column(
        ForeignKey("workflow_steps.id"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="pending"
    )

    attempt_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default="0"
    )

    queued_at: Mapped[datetime | None] = mapped_column(DateTime)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)

    output: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    error: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint(
            "workflow_run_id",
            "workflow_step_id",
            name="uq_workflow_step_run"
        ),
        CheckConstraint(
            "status IN ('pending', 'queued', 'active', 'completed', 'failed')",
            name="ck_workflow_step_run_status"
        ),
        CheckConstraint(
            "attempt_count >= 0",
            name="ck_workflow_step_run_attempt_count"
        ),
        Index(
            "idx_workflow_step_runs_status",
            "status",
            "queued_at"
        ),
        Index(
            "idx_workflow_step_runs_run",
            "workflow_run_id"
        ),
    )


class WorkflowRunStatus(str, PythonEnum):
    PENDING = "pending"
    ACTIVE = "active"
    FAILED = "failed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    idempotency_key: Mapped[str] = mapped_column(String, unique=True)
    status: Mapped[WorkflowRunStatus | None] = mapped_column(
        ENUM(
            WorkflowRunStatus,
            name="workflow_status",
            values_callable=lambda enum: [item.value for item in enum],
            create_type=False,
        ),
        nullable=True,
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    trigger_type: Mapped[str | None] = mapped_column(String(50))
    triggered_by_user_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.user_id"))
    trigger_metadata: Mapped[dict | None] = mapped_column(JSONB)


class WorkflowLog(Base):
    __tablename__ = "workflow_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_run_id: Mapped[int] = mapped_column(ForeignKey("workflow_runs.id"))
    workflow_step_id: Mapped[int] = mapped_column(ForeignKey("workflow_steps.id"))
    status: Mapped[str | None] = mapped_column(String(10), nullable=True)
    log: Mapped[str | None] = mapped_column(String)
    execution_timestamp: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())