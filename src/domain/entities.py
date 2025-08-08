from abc import (
    ABC,
    abstractmethod,
)
from typing import (
    List,
    Optional,
)


class BuildingInterface(ABC):
    @property
    @abstractmethod
    def id(self) -> Optional[int]:
        pass

    @property
    @abstractmethod
    def address(self) -> str:
        pass

    @property
    @abstractmethod
    def latitude(self) -> float:
        pass

    @property
    @abstractmethod
    def longitude(self) -> float:
        pass


class ActivityInterface(ABC):
    @property
    @abstractmethod
    def id(self) -> Optional[int]:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def parent_id(self) -> Optional[int]:
        pass


class OrganizationInterface(ABC):
    @property
    @abstractmethod
    def id(self) -> Optional[int]:
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def phone_numbers(self) -> List[str]:
        pass

    @property
    @abstractmethod
    def building_id(self) -> int:
        pass

    @property
    @abstractmethod
    def activity_ids(self) -> List[int]:
        pass


class Building(BuildingInterface):
    def __init__(
        self, address: str, latitude: float, longitude: float, id: Optional[int] = None
    ):
        self._id = id
        self._address = address
        self._latitude = latitude
        self._longitude = longitude

    @property
    def id(self) -> Optional[int]:
        return self._id

    @property
    def address(self) -> str:
        return self._address

    @property
    def latitude(self) -> float:
        return self._latitude

    @property
    def longitude(self) -> float:
        return self._longitude


class Activity(ActivityInterface):
    def __init__(
        self, name: str, parent_id: Optional[int] = None, id: Optional[int] = None
    ):
        self._id = id
        self._name = name
        self._parent_id = parent_id

    @property
    def id(self) -> Optional[int]:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def parent_id(self) -> Optional[int]:
        return self._parent_id


class Organization(OrganizationInterface):
    def __init__(
        self,
        name: str,
        phone_numbers: List[str],
        building_id: int,
        activity_ids: List[int],
        id: Optional[int] = None,
    ):
        self._id = id
        self._name = name
        self._phone_numbers = phone_numbers
        self._building_id = building_id
        self._activity_ids = activity_ids

    @property
    def id(self) -> Optional[int]:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def phone_numbers(self) -> List[str]:
        return self._phone_numbers

    @property
    def building_id(self) -> int:
        return self._building_id

    @property
    def activity_ids(self) -> List[int]:
        return self._activity_ids
