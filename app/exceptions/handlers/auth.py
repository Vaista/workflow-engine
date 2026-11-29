from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.exceptions.auth import UserNotAuthorizedException, UserNotAuthenticatedException


def register_auth_handlers(app: FastAPI):

    @app.exception_handler(UserNotAuthenticatedException)
    async def user_not_authenticated_handler(request: Request, exc: UserNotAuthenticatedException):
        return JSONResponse(
            status_code=401,
            content={
                "error": {
                    "code": "USER_NOT_AUTHENTICATED",
                    "message": "User is not authenticated."
                }
            },
        )

    @app.exception_handler(UserNotAuthorizedException)
    async def user_not_authorized_handler(request: Request, exc: UserNotAuthorizedException):
        return JSONResponse(
            status_code=403,
            content={
                "error": {
                    "code": "USER_NOT_AUTHORIZED",
                    "message": "User is not authorized to perform this action."
                }
            },
        )