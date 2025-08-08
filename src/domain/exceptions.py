class DomainError(Exception):
    """Базовый класс для всех доменных исключений"""

    pass


class ActivityDepthError(DomainError):
    """Ошибка превышения максимальной вложенности деятельностей (3 уровня)"""

    pass


class OrganizationNotFoundError(DomainError):
    pass
