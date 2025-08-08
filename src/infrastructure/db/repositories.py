from typing import (
    List,
    Optional,
)

from sqlalchemy import (
    and_,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.domain.entities import (
    Activity,
    Building,
    Organization,
)
from src.domain.repositories import (
    IActivityRepository,
    IBuildingRepository,
    IOrganizationRepository,
)
from src.infrastructure.db.models import (
    ActivityModel,
    BuildingModel,
    OrganizationModel,
)


class OrganizationRepository(IOrganizationRepository):
    """
    Инфраструктурный репозиторий организаций
    """

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Optional[Organization]:
        q = await self._session.execute(
            select(OrganizationModel)
            .join(OrganizationModel.activities)
            .options(selectinload(OrganizationModel.activities))
            .where(OrganizationModel.id == id)
        )
        building = q.scalar_one_or_none()
        return building.to_domain() if building else None

    async def list_by_building(self, building_id: int) -> List[Organization]:
        q = (
            select(OrganizationModel)
            .options(selectinload(OrganizationModel.activities))
            .where(OrganizationModel.building_id == building_id)
        )
        res = await self._session.execute(q)
        return [org.to_domain() for org in res.scalars().all()]

    async def list_by_activity(self, activity_ids: List[int]) -> List[Organization]:
        q = (
            select(OrganizationModel)
            .join(OrganizationModel.activities)
            .options(selectinload(OrganizationModel.activities))
            .where(ActivityModel.id.in_(activity_ids))
        )
        res = await self._session.execute(q)
        return [org.to_domain() for org in res.scalars().all()]

    async def list_by_geo(
        self,
        lat: float,
        lon: float,
        radius: Optional[float] = None,
        rect: Optional[dict] = None,
    ) -> List[Organization]:
        # Базовый запрос с загрузкой типов деятельности
        q = (
            select(OrganizationModel)
            .join(OrganizationModel.building)
            .options(selectinload(OrganizationModel.activities))
        )

        if rect:
            # Поиск по прямоугольной области - использует составной индекс idx_buildings_lat_lon_rect
            q = q.where(
                and_(
                    BuildingModel.latitude >= rect['lat_min'],
                    BuildingModel.latitude <= rect['lat_max'],
                    BuildingModel.longitude >= rect['lon_min'],
                    BuildingModel.longitude <= rect['lon_max'],
                )
            )
        elif radius:
            # Поиск по радиусу с использованием GiST индекса (более эффективно)
            from sqlalchemy import func

            q = q.where(
                func.point(BuildingModel.latitude, BuildingModel.longitude).op('<->')(
                    func.point(lat, lon)
                )
                < radius
            )
        else:
            # Если не указан ни радиус, ни прямоугольник, возвращаем пустой список
            return []

        res = await self._session.execute(q)
        return [org.to_domain() for org in res.scalars().all()]

    async def list_by_name(self, name: str) -> List[Organization]:
        q = (
            select(OrganizationModel)
            .options(selectinload(OrganizationModel.activities))
            .where(OrganizationModel.name.ilike(f'%{name}%'))
        )
        res = await self._session.execute(q)
        return [org.to_domain() for org in res.scalars().all()]

    async def list_all(self, offset: int = 0, limit: int = 100) -> List[Organization]:
        q = (
            select(OrganizationModel)
            .options(selectinload(OrganizationModel.activities))
            .offset(offset)
            .limit(limit)
        )
        res = await self._session.execute(q)
        return [org.to_domain() for org in res.scalars().all()]

    async def create(self, organization: Organization) -> Organization:
        obj = OrganizationModel.from_domain(organization)
        self._session.add(obj)
        await self._session.commit()
        await self._session.refresh(obj)
        return obj.to_domain()


class BuildingRepository(IBuildingRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Optional[Building]:
        obj = await self._session.get(BuildingModel, id)
        return obj.to_domain() if obj else None

    async def list_all(self, offset: int = 0, limit: int = 100) -> List[Building]:
        q = select(BuildingModel).offset(offset).limit(limit)
        res = await self._session.execute(q)
        return [b.to_domain() for b in res.scalars().all()]

    async def create(self, building: Building) -> Building:
        obj = BuildingModel.from_domain(building)
        self._session.add(obj)
        await self._session.commit()
        await self._session.refresh(obj)
        return obj.to_domain()


class ActivityRepository(IActivityRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, id: int) -> Optional[Activity]:
        obj = await self._session.get(ActivityModel, id)
        return obj.to_domain() if obj else None

    async def list_all(self, offset: int = 0, limit: int = 100) -> List[Activity]:
        q = select(ActivityModel).offset(offset).limit(limit)
        res = await self._session.execute(q)
        return [a.to_domain() for a in res.scalars().all()]

    async def get_descendants(
        self, activity_id: int, max_depth: int = 3
    ) -> List[Activity]:
        # Рекурсивно получить все вложенные деятельности до max_depth
        result = []

        async def _collect(current_id, depth):
            if depth > max_depth:
                return
            q = select(ActivityModel).where(ActivityModel.parent_id == current_id)
            res = await self._session.execute(q)
            children = res.scalars().all()
            for child in children:
                result.append(child.to_domain())
                await _collect(child.id, depth + 1)

        await _collect(activity_id, 1)
        return result

    async def create(self, activity: Activity) -> Activity:
        obj = ActivityModel.from_domain(activity)
        self._session.add(obj)
        await self._session.commit()
        await self._session.refresh(obj)
        return obj.to_domain()
