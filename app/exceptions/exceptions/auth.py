from app.exceptions.exceptions.base import AppException


class UserNotAuthenticatedException(AppException):
    pass

class UserNotAuthorizedException(AppException):
    pass