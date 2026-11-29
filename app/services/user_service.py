from sqlalchemy.orm import Session


from app.exceptions.exceptions.organizations import OrganizationNotFoundException, OrganizationUnitNotFoundException
from app.exceptions.exceptions.users import UserAlreadyExistsException, UserNotFoundException
from app.exceptions.exceptions.auth import UserNotAuthorizedException
from app.repositories.user_repository import UserRepository
from app.repositories.organization_repository import OrganizationRepository
from app.schemas.users import UserCreate
from app.schemas.auth import CurrentUser


class UserService:
    def __init__(self, user_repository: UserRepository, organization_repository: OrganizationRepository, session: Session):
        self.user_repository = user_repository
        self.organization_repository = organization_repository
        self.session = session

    def create_user(self, user_data: UserCreate, current_user: CurrentUser):
        if user_data.org_id != current_user.org_id:
            raise UserNotAuthorizedException()
        if user_data.org_unit_id != current_user.org_unit_id:
            raise UserNotAuthorizedException()
        try:
            # Check if the user already exists
            existing_user = self.user_repository.get_user_by_email(user_data.email)
            if existing_user:
                raise UserAlreadyExistsException()
            # Check if valid organization_id is provided
            if current_user.org_id is not None:
                organization = self.organization_repository.get_organization(current_user.org_id)
                if not organization:
                    raise OrganizationNotFoundException("Invalid organization_id provided.")
            # Check if valid organization_unit_id is provided
            if current_user.org_unit_id is not None:
                organization_unit = self.organization_repository.get_organization_unit_by_id(current_user.org_id, current_user.org_unit_id)
                if not organization_unit:
                    raise OrganizationUnitNotFoundException()
            new_user = self.user_repository.create_user(user_data)
            self.session.commit()
            return new_user
        except Exception as e:
            self.session.rollback()
            raise e

    def get_user_by_email(self, email: str, current_user: CurrentUser):
        user = self.user_repository.get_user_by_email(email)
        if not user:
            raise UserNotFoundException()
        if user.org_id != current_user.org_id:
            raise UserNotFoundException()
        if user.org_unit_id != current_user.org_unit_id:
            raise UserNotAuthorizedException()
        return user