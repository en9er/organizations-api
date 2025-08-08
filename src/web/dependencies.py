from fastapi import (
    Depends,
    HTTPException,
    Security,
    status,
)
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.services import (
    ActivityService,
    BuildingService,
    OrganizationService,
)
from src.infrastructure.config import config
from src.infrastructure.db.repositories import (
    ActivityRepository,
    BuildingRepository,
    OrganizationRepository,
)
from src.infrastructure.db.session import get_session

API_KEY = config.APP.API_SECRET
API_KEY_NAME = 'X-API-Key'
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)


async def get_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid API Key',
        )
    return api_key


async def get_organization_service(session: AsyncSession = Depends(get_session)):
    org_repo = OrganizationRepository(session)
    act_repo = ActivityRepository(session)
    return OrganizationService(org_repo, act_repo)


async def get_building_service(session: AsyncSession = Depends(get_session)):
    repo = BuildingRepository(session)
    return BuildingService(repo)


async def get_activity_service(session: AsyncSession = Depends(get_session)):
    repo = ActivityRepository(session)
    return ActivityService(repo)
