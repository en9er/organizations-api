from abc import (
    ABC,
    abstractmethod,
)
from typing import (
    List,
    Optional,
)

from src.domain.entities import (
    ActivityInterface,
    BuildingInterface,
    OrganizationInterface,
)


class IOrganizationRepository(ABC):
    """
    Интерфейс репозитория организаций
    """

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[OrganizationInterface]:
        """Получить организацию по идентификатору"""
        pass

    @abstractmethod
    async def list_by_building(self, building_id: int) -> List[OrganizationInterface]:
        """Список всех организаций, находящихся в конкретном здании"""
        pass

    @abstractmethod
    async def list_by_activity(
        self, activity_ids: List[int]
    ) -> List[OrganizationInterface]:
        """Список всех организаций, относящихся к указанным видам деятельности (с учетом вложенности)"""
        pass

    @abstractmethod
    async def list_by_geo(
        self,
        lat: float,
        lon: float,
        radius: Optional[float] = None,
        rect: Optional[dict] = None,
    ) -> List[OrganizationInterface]:
        """Список организаций, находящихся в радиусе или прямоугольной области относительно точки"""
        pass

    @abstractmethod
    async def list_by_name(self, name: str) -> List[OrganizationInterface]:
        """Поиск организаций по названию (частичное совпадение)"""
        pass

    @abstractmethod
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[OrganizationInterface]:
        """Список всех организаций (пагинация)"""
        pass

    @abstractmethod
    async def create(
        self, organization: OrganizationInterface
    ) -> OrganizationInterface:
        """Создать организацию"""
        pass


class IBuildingRepository(ABC):
    """
    Интерфейс репозитория зданий
    """

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[BuildingInterface]:
        """Получить здание по идентификатору"""
        pass

    @abstractmethod
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[BuildingInterface]:
        """Список всех зданий (пагинация)"""
        pass

    @abstractmethod
    async def create(self, building: BuildingInterface) -> BuildingInterface:
        """Создать здание"""
        pass


class IActivityRepository(ABC):
    """
    Интерфейс репозитория деятельностей
    """

    @abstractmethod
    async def get_by_id(self, id: int) -> Optional[ActivityInterface]:
        """Получить деятельность по идентификатору"""
        pass

    @abstractmethod
    async def list_all(
        self, offset: int = 0, limit: int = 100
    ) -> List[ActivityInterface]:
        """Список всех деятельностей (пагинация)"""
        pass

    @abstractmethod
    async def get_descendants(
        self, activity_id: int, max_depth: int = 3
    ) -> List[ActivityInterface]:
        """Получить все вложенные деятельности (до 3 уровней)"""
        pass

    @abstractmethod
    async def create(self, activity: ActivityInterface) -> ActivityInterface:
        """Создать деятельность"""
        pass
