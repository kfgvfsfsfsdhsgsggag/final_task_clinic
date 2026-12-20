class AppError(Exception):
    status = 400
    message = "Invalid request"

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)


class NotFound(AppError):
    status = 404


class UserNotFound(NotFound):
    message = "User not found"


class Conflict(AppError):
    status = 409
    message = "Conflicting data"


class Unauthorized(AppError):
    status = 401
    message = "Invalid or expired credentials"


class Forbidden(AppError):
    status = 403
    message = "Access denied"


class StorageError(AppError):
    status = 503
    message = "Lab storage unavailable"
