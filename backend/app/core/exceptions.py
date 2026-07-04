"""Domain and application-level exceptions."""
from __future__ import annotations


class AppError(Exception):
    """Base class for all application errors."""


class NotFoundError(AppError):
    """A requested resource does not exist."""


class ValidationError(AppError):
    """Input failed validation."""


class ExternalServiceError(AppError):
    """An upstream service (Apollo, Claude, website) failed."""


class ApolloError(ExternalServiceError):
    pass


class ExaError(ExternalServiceError):
    pass


class TavilyError(ExternalServiceError):
    pass


class WebsiteFetchError(ExternalServiceError):
    pass


class AnalystError(ExternalServiceError):
    pass
