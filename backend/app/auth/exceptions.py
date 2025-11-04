class AuthError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class UnauthorizedError(AuthError):
    def __init__(self, message: str = "Unauthorized", status_code: int = 403):
        super().__init__(message, status_code)

class InvalidTokenError(AuthError):
    def __init__(self, message: str = "Invalid token", status_code: int = 401):
        super().__init__(message, status_code)

class ForbiddenError(AuthError):
    def __init__(self, message: str = "Forbidden", status_code: int = 403):
        super().__init__(message, status_code)
