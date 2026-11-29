from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from uuid import UUID

from app.models.organization import OrganizationUnits
from app.models.rbac import Permissions, RolePermissions, TeamRoles, UserRoles, Teams, UserTeams, Roles, PlatformAdmins
from app.models.user import Users


class PermissionRepository:

    def __init__(self, session: Session):
        self.session = session

    def get_user_permissions(
        self,
        user_id: UUID,
    ) -> set[str]:

        # Directly assigned permissions

        stmt = (
            select(Permissions.name)
            .distinct()
            .select_from(Users)
            .join(UserRoles, UserRoles.user_id == Users.user_id)
            .join(Roles, 
                  and_(
                        Roles.id == UserRoles.role_id,
                        Roles.org_id == Users.org_id
                    )
            )
            .join(RolePermissions, RolePermissions.role_id == Roles.id)
            .join(Permissions, Permissions.id == RolePermissions.permission_id)
            .where(Users.user_id == user_id, Users.is_active == True)
        )

        user_permissions = self.session.execute(stmt).scalars().all()

        # Permissions from teams
        
        stmt = (
            select(Permissions.name)
            .distinct()
            .select_from(Users)
            .join(UserTeams, UserTeams.user_id == Users.user_id)
            .join(Teams, and_(
                Teams.id == UserTeams.team_id,
                Teams.org_unit_id == Users.org_unit_id),
            )
            .join(
                OrganizationUnits,
                and_(
                    OrganizationUnits.org_unit_id == Teams.org_unit_id,
                    OrganizationUnits.org_id == Users.org_id,
                ),
            )
            .join(TeamRoles, TeamRoles.team_id == Teams.id)
            .join(Roles, and_(
                Roles.id == TeamRoles.role_id,
                Roles.org_id == Users.org_id),
            )
            .join(RolePermissions, RolePermissions.role_id == Roles.id)
            .join(Permissions, Permissions.id == RolePermissions.permission_id)
            .where(Users.user_id == user_id, Users.is_active == True)
        )

        team_permissions = self.session.execute(stmt).scalars().all()

        return set(user_permissions) | set(team_permissions)

    def is_plateform_admin(self, user_id: UUID) -> bool:

        stmt = select(PlatformAdmins).where(PlatformAdmins.user_id == user_id)

        result = self.session.execute(stmt).scalars().first()
        return result is not None