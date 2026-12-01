from app.db.base import Base

from uuid import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import VARCHAR, ForeignKey, UniqueConstraint


class Teams(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_unit_id: Mapped[int] = mapped_column(ForeignKey("organization_units.org_unit_id"), nullable=False)
    name: Mapped[str] = mapped_column(VARCHAR(30), nullable=False)

    __table_args__ = (
            UniqueConstraint(
                "org_unit_id",
                "name",
                name="uq_org_unit_team_name",
            ),
        )


class UserTeams(Base):
    __tablename__ = "user_teams"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False)


class Roles(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.org_id"), nullable=False)
    name: Mapped[str] = mapped_column(VARCHAR(20), nullable=False)

    __table_args__ = (
            UniqueConstraint(
                "org_id",
                "name",
                name="uq_org_role_name",
            ),
        )


class Permissions(Base):
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(VARCHAR(80), nullable=False, unique=True)


class RolePermissions(Base):
    __tablename__ = "role_permissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    permission_id: Mapped[int] = mapped_column(ForeignKey("permissions.id"), nullable=False)

    __table_args__ = (
            UniqueConstraint(
                "role_id",
                "permission_id",
                name="uq_role_permission",
            ),
        )


class UserRoles(Base):
    __tablename__ = "user_roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)

    __table_args__ = (
            UniqueConstraint(
                "user_id",
                "role_id",
                name="uq_user_role",
            ),
        )


class TeamRoles(Base):
    __tablename__ = "team_roles"

    id: Mapped[int] = mapped_column(primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)

    __table_args__ = (
            UniqueConstraint(
                "team_id",
                "role_id",
                name="uq_team_role",
            ),
        )


class PlatformAdmins(Base):
    __tablename__ = "platform_admins"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.user_id"), primary_key=True)