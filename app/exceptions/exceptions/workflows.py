from app.exceptions.exceptions.base import AppException


class WorkflowAlreadyExists(AppException):
    pass


class WorkflowNotFound(AppException):
    pass


class WorkflowInactive(AppException):
    pass


class DuplicateWorkflowStepNumber(AppException):
    pass


class InvalidWorkflowStepNumber(AppException):
    pass


class WorkflowStepNotFound(AppException):
    pass


class WorkflowStepsMissing(AppException):
    pass

class WorkflowRunNotFound(AppException):
    pass