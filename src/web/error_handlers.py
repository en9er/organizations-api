import logging

from fastapi import (
    Request,
    status,
)
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    ActivityDepthError,
    DomainError,
    OrganizationNotFoundError,
)

logger = logging.getLogger(__name__)


def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Обработчик доменных ошибок (ActivityDepthError, DomainError и др.)
    Возвращает JSON с описанием ошибки и статусом 400.
    """
    if not isinstance(exc, DomainError):
        logger.exception('Unexpected error occurred')
        raise exc

    status_code = status.HTTP_400_BAD_REQUEST

    if isinstance(exc, OrganizationNotFoundError):
        status_code = status.HTTP_404_NOT_FOUND
    if isinstance(exc, ActivityDepthError):
        status_code = status.HTTP_400_BAD_REQUEST
    elif isinstance(exc, DomainError):
        status_code = status.HTTP_400_BAD_REQUEST

    return JSONResponse(
        status_code=status_code,
        content={
            'detail': str(exc),
            'type': exc.__class__.__name__,
            'status': status_code,
        },
    )
