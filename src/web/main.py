from fastapi import FastAPI

from src.domain.exceptions import DomainError
from src.infrastructure.config import config
from src.web.api.v1 import organizations
from src.web.error_handlers import domain_error_handler

app = FastAPI(
    title=config.APP.TITLE,
    description=config.APP.DESCRIPTION,
    version=config.APP.VERSION,
    openapi_tags=[
        {
            'name': 'organizations',
            'description': 'Операции с организациями. Включает поиск по различным критериям, географический поиск и получение информации об организациях.',
        },
    ],
)

# Подключаем роутеры
app.include_router(organizations.router, prefix='/api/v1')

# Подключаем обработчики ошибок
app.add_exception_handler(DomainError, domain_error_handler)
