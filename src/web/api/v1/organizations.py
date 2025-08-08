from typing import (
    List,
    Optional,
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)

from src.domain.services import OrganizationService
from src.web.dependencies import (
    get_api_key,
    get_organization_service,
)
from src.web.dto.organization import OrganizationDTO

router = APIRouter(
    prefix='/organizations', tags=['organizations'], dependencies=[Depends(get_api_key)]
)


@router.get(
    '/by-building/{building_id}',
    response_model=List[OrganizationDTO],
    summary='Получить организации по зданию',
    description='Возвращает список всех организаций, расположенных в указанном здании',
)
async def organizations_by_building(
    building_id: int = Path(..., description='ID здания', example=123),
    service: OrganizationService = Depends(get_organization_service),
):
    """Список организаций в конкретном здании"""
    orgs = await service.list_by_building(building_id)
    return [
        OrganizationDTO.model_validate(org).model_dump(by_alias=False) for org in orgs
    ]


@router.get(
    '/by-activity/{activity_id}',
    response_model=List[OrganizationDTO],
    summary='Получить организации по виду деятельности',
    description='Возвращает список организаций по указанному виду деятельности с учетом вложенности категорий',
)
async def organizations_by_activity(
    activity_id: int = Path(..., description='ID вида деятельности', example=1),
    service: OrganizationService = Depends(get_organization_service),
):
    """Список организаций по виду деятельности (с учетом вложенности)"""
    orgs = await service.list_by_activity(activity_id)
    return [
        OrganizationDTO.model_validate(org).model_dump(by_alias=False) for org in orgs
    ]


@router.get(
    '/by-geo/',
    response_model=List[OrganizationDTO],
    summary='Поиск организаций по географическим координатам',
    description='Поиск организаций по радиусу от точки или в прямоугольной области. Можно использовать либо radius, либо координаты прямоугольника (lat_min, lat_max, lon_min, lon_max)',
)
async def organizations_by_geo(
    lat: float = Query(..., description='Широта центральной точки', example=55.7558),
    lon: float = Query(..., description='Долгота центральной точки', example=37.6176),
    radius: Optional[float] = Query(
        None, description='Радиус поиска в километрах', example=5.0
    ),
    lat_min: Optional[float] = Query(
        None,
        description='Минимальная широта для прямоугольной области',
        example=55.7500,
    ),
    lat_max: Optional[float] = Query(
        None,
        description='Максимальная широта для прямоугольной области',
        example=55.7600,
    ),
    lon_min: Optional[float] = Query(
        None,
        description='Минимальная долгота для прямоугольной области',
        example=37.6100,
    ),
    lon_max: Optional[float] = Query(
        None,
        description='Максимальная долгота для прямоугольной области',
        example=37.6200,
    ),
    service: OrganizationService = Depends(get_organization_service),
):
    """Список организаций по географическим координатам (радиус или прямоугольная область)"""
    rect = None
    if all(v is not None for v in [lat_min, lat_max, lon_min, lon_max]):
        rect = {
            'lat_min': lat_min,
            'lat_max': lat_max,
            'lon_min': lon_min,
            'lon_max': lon_max,
        }
    orgs = await service.list_by_geo(lat, lon, radius=radius, rect=rect)
    return [
        OrganizationDTO.model_validate(org).model_dump(by_alias=False) for org in orgs
    ]


@router.get(
    '/{org_id}',
    response_model=OrganizationDTO,
    summary='Получить организацию по ID',
    description='Возвращает подробную информацию об организации по её уникальному идентификатору',
)
async def get_organization(
    org_id: int = Path(..., description='ID организации', example=1),
    service: OrganizationService = Depends(get_organization_service),
):
    """Получить организацию по id"""
    org = await service.get_by_id(org_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Организация с ID {org_id} не найдена',
        )
    return OrganizationDTO.model_validate(org).model_dump(by_alias=False)


@router.get(
    '/search/',
    response_model=List[OrganizationDTO],
    summary='Поиск организаций',
    description='Поиск организаций по названию или виду деятельности. Если указаны оба параметра, приоритет отдается поиску по названию',
)
async def search_organizations(
    name: Optional[str] = Query(
        None, description='Название организации для поиска', example='Рога и Копыта'
    ),
    activity_id: Optional[int] = Query(
        None, description='ID вида деятельности для поиска', example=1
    ),
    service: OrganizationService = Depends(get_organization_service),
):
    """Поиск организаций по названию или по виду деятельности (с учетом вложенности)"""
    if not name and not activity_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Необходимо указать либо название организации, либо ID вида деятельности',
        )

    if name:
        orgs = await service.list_by_name(name)
    elif activity_id:
        orgs = await service.list_by_activity(activity_id)
    else:
        return []

    return [
        OrganizationDTO.model_validate(org).model_dump(by_alias=False) for org in orgs
    ]
