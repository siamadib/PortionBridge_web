"""
Global API error boundary & security headers middleware.
"""
import traceback
from django.conf import settings
from django.db import OperationalError, ProgrammingError
from .response import fail


class ErrorBoundaryMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            response = self.get_response(request)
        except OperationalError as exc:
            if request.path.startswith("/api/"):
                return fail(
                    f"Database connection error (is XAMPP MySQL running?): {exc}",
                    status=503,
                    code="DB_UNAVAILABLE",
                )
            raise
        except ProgrammingError as exc:
            if request.path.startswith("/api/"):
                return fail(
                    f"Database query error: {exc}",
                    status=500,
                    code="DB_ERROR",
                )
            raise
        except Exception as exc:
            if request.path.startswith("/api/"):
                msg = str(exc) if settings.DEBUG else "Internal server error"
                if settings.DEBUG:
                    traceback.print_exc()
                return fail(msg, status=500, code="SERVER_ERROR")
            raise

        response["X-Content-Type-Options"] = "nosniff"
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response
