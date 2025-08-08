from typing import (
    Any,
    Optional,
)

from pydantic import (
    AnyUrl,
    Field,
    field_validator,
)
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class _AsyncPostgresDsn(AnyUrl):
    allowed_schemes = {'postgres', 'postgresql', 'postgresql+asyncpg'}
    user_required = True


class PostgresConfig(BaseSettings):
    HOST: str = Field(default='localhost')
    PORT: int = Field(default=5432)
    USER: str = Field(default='postgres')
    PASSWORD: str = Field(default='postgres')
    DB: str = Field(default='postgres')
    URI: Optional[str] = None

    @field_validator('URI', mode='before')
    def assemble_async_db_connection(cls, v: Optional[str], info) -> Any:
        if isinstance(v, str):
            return v
        db = info.data.get('DB')
        path = f'{db}' if db else ''
        url = _AsyncPostgresDsn.build(
            scheme='postgresql+asyncpg',
            username=info.data.get('USER'),
            password=info.data.get('PASSWORD'),
            host=info.data.get('HOST'),
            port=info.data.get('PORT'),
            path=path,
        )
        return str(url)

    model_config = SettingsConfigDict(env_prefix='POSTGRES_')


class AppConfig(BaseSettings):
    """Конфигурация FastAPI приложения"""

    HOST: str = Field(default='0.0.0.0', description='Хост для запуска приложения')
    PORT: int = Field(default=8000, description='Порт для запуска приложения')
    DEBUG: bool = Field(default=False, description='Режим отладки')
    TITLE: str = Field(default='API Организаций', description='Название приложения')
    API_SECRET: str = Field(
        default='really_secret_key', description='Статический апи ключ'
    )
    DESCRIPTION: str = Field(
        default='API организаций',
        description='Описание приложения',
    )
    VERSION: str = Field(default='1.0.0', description='Версия приложения')

    model_config = SettingsConfigDict(
        env_prefix='APP_',
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore',
    )


class Config(BaseSettings):
    """Основная конфигурация приложения"""

    # Подконфигурации
    POSTGRESQL: PostgresConfig = Field(
        default_factory=PostgresConfig, description='Настройки postgres'
    )
    APP: AppConfig = Field(
        default_factory=AppConfig, description='Настройки приложения'
    )

    model_config = SettingsConfigDict(
        env_file='.env', env_file_encoding='utf-8', case_sensitive=False, extra='ignore'
    )


config = Config()
