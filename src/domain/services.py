from abc import (
    ABC,
    abstractmethod,
)
from typing import (
    List,
    Optional,
)

from src.domain.entities import (
    Activity,
    ActivityInterface,
    BuildingInterface,
    OrganizationInterface,
)
from src.domain.exceptions import (
    ActivityDepthError,
    OrganizationNotFoundError,
)
from src.domain.repositories import (
    IActivityRepository,
    IBuildingRepository,
    IOrganizationRepository,
)


class IOrganizationService(ABC):
    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[OrganizationInterface]:
        pass

    @abstractmethod
    async def list_by_building(self, building_id: int) -> List[OrganizationInterface]:
        pass

    @abstractmethod
    async def list_by_activity(self, activity_id: int) -> List[OrganizationInterface]:
        pass

    @abstractmethod
    async def list_by_geo(
        self,
        lat: float,
        lon: float,
        radius: Optional[float] = None,
        rect: Optional[dict] = None,
    ) -> List[OrganizationInterface]:
        pass

    @abstractmethod
    async def list_by_name(self, name: str) -> List[OrganizationInterface]:
        pass

    @abstractmethod
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[OrganizationInterface]:
        pass


class IBuildingService(ABC):
    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[BuildingInterface]:
        pass

    @abstractmethod
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[BuildingInterface]:
        pass


class IActivityService(ABC):
    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[ActivityInterface]:
        pass

    @abstractmethod
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[ActivityInterface]:
        pass

    @abstractmethod
    async def get_descendants(
        self, activity_id: int, max_depth: int = 3
    ) -> List[ActivityInterface]:
        pass

    @abstractmethod
    async def create_activity(
        self, name: str, parent_id: Optional[int] = None
    ) -> ActivityInterface:
        pass


class OrganizationService(IOrganizationService):
    def __init__(
        self, org_repo: IOrganizationRepository, activity_repo: IActivityRepository
    ):
        self._org_repo = org_repo
        self._activity_repo = activity_repo

    async def get_by_id(self, id: int) -> Optional[OrganizationInterface]:
        org = await self._org_repo.get_by_id(id)
        if not org:
            raise OrganizationNotFoundError()
        return org

    async def list_by_building(self, building_id: int) -> List[OrganizationInterface]:
        return await self._org_repo.list_by_building(building_id)

    async def list_by_activity(self, activity_id: int) -> List[OrganizationInterface]:
        # Получаем все id вложенных деятельностей
        activity_ids = [activity_id]
        descendants = await self._activity_repo.get_descendants(
            activity_id, max_depth=3
        )
        activity_ids.extend([a.id for a in descendants if a.id is not None])
        return await self._org_repo.list_by_activity(activity_ids)

    async def list_by_geo(
        self,
        lat: float,
        lon: float,
        radius: Optional[float] = None,
        rect: Optional[dict] = None,
    ) -> List[OrganizationInterface]:
        return await self._org_repo.list_by_geo(lat, lon, radius, rect)

    async def list_by_name(self, name: str) -> List[OrganizationInterface]:
        return await self._org_repo.list_by_name(name)

    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[OrganizationInterface]:
        return await self._org_repo.list_all(offset, limit)


class BuildingService(IBuildingService):
    def __init__(self, building_repo: IBuildingRepository):
        self._building_repo = building_repo

    async def get_by_id(self, id: int) -> Optional[BuildingInterface]:
        return await self._building_repo.get_by_id(id)

    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[BuildingInterface]:
        return await self._building_repo.list_all(offset, limit)


class ActivityService(IActivityService):
    """
    Сервис для работы с деятельностями
    """

    def __init__(self, activity_repo: IActivityRepository):
        self._repo = activity_repo

    async def get_by_id(self, id: int) -> Optional[ActivityInterface]:
        return await self._repo.get_by_id(id)

    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[ActivityInterface]:
        return await self._repo.list_all(offset, limit)

    async def get_descendants(
        self, activity_id: int, max_depth: int = 3
    ) -> List[ActivityInterface]:
        return await self._repo.get_descendants(activity_id, max_depth)

    async def create_activity(
        self, name: str, parent_id: Optional[int] = None
    ) -> ActivityInterface:
        # Проверка глубины вложенности (используем уже реализованную логику)
        depth = 1
        current = parent_id
        while current is not None:
            parent = await self._repo.get_by_id(current)
            if parent is None:
                break
            current = parent.parent_id
            depth += 1
            if depth > 3:
                raise ActivityDepthError(
                    'Максимальная вложенность деятельностей — 3 уровня'
                )
        activity = Activity(name=name, parent_id=parent_id)
        return await self._repo.create(activity)
