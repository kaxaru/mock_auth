class AppError(Exception):
    status_code = 500

    def __init__(
        self,
        detail: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.detail = detail
        self.headers = headers or {}
        super().__init__(detail)


class BadRequestError(AppError):
    status_code = 400


class AuthenticationError(AppError):
    status_code = 401

    def __init__(
        self,
        detail: str,
        *,
        headers: dict[str, str] | None = None,
    ) -> None:
        auth_headers = {"WWW-Authenticate": "Bearer"}
        if headers:
            auth_headers.update(headers)
        super().__init__(detail, headers=auth_headers)


class PermissionDeniedError(AppError):
    status_code = 403


class NotFoundError(AppError):
    status_code = 404


class ConflictError(AppError):
    status_code = 409


class ConfigurationError(AppError):
    status_code = 500
