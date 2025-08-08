from typing import Optional

from sqlalchemy import (
    Column,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from src.domain.entities import (
    Activity,
    Building,
    Organization,
)
from src.infrastructure.db.base import Base

organization_activity = Table(
    'organization_activity',
    Base.metadata,
    Column(
        'organization_id', Integer, ForeignKey('organizations.id'), primary_key=True
    ),
    Column('activity_id', Integer, ForeignKey('activities.id'), primary_key=True),
)


class BuildingModel(Base):
    __tablename__ = 'buildings'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    address: Mapped[str] = mapped_column(String, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    organizations = relationship('OrganizationModel', back_populates='building')

    # Индексы для геопространственного поиска
    __table_args__ = (
        # по прямоугольной области
        Index('idx_buildings_lat_lon_rect', 'latitude', 'longitude'),
        # поиск по диапазону широт
        Index('idx_buildings_latitude_range', 'latitude'),
        # поиск по диапазону долгот
        Index('idx_buildings_longitude_range', 'longitude'),
    )

    def to_domain(self) -> Building:
        return Building(
            id=self.id,
            address=self.address,
            latitude=self.latitude,
            longitude=self.longitude,
        )

    @classmethod
    def from_domain(cls, building: Building) -> 'BuildingModel':
        return cls(
            id=building.id,
            address=building.address,
            latitude=building.latitude,
            longitude=building.longitude,
        )


class ActivityModel(Base):
    __tablename__ = 'activities'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey('activities.id'), nullable=True
    )
    organizations = relationship(
        'OrganizationModel',
        secondary=organization_activity,
        back_populates='activities',
    )

    # Индексы для оптимизации поиска
    __table_args__ = (
        # Индекс для поиска по родительскому виду деятельности
        Index('idx_activities_parent_id', 'parent_id'),
        # Индекс для поиска по названию
        Index('idx_activities_name', 'name'),
    )

    def to_domain(self) -> Activity:
        return Activity(id=self.id, name=self.name, parent_id=self.parent_id)

    @classmethod
    def from_domain(cls, activity: Activity) -> 'ActivityModel':
        return cls(id=activity.id, name=activity.name, parent_id=activity.parent_id)


class OrganizationModel(Base):
    __tablename__ = 'organizations'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    phone_numbers: Mapped[str] = mapped_column(String, nullable=False)
    building_id: Mapped[int] = mapped_column(
        Integer, ForeignKey('buildings.id'), nullable=False
    )

    building = relationship('BuildingModel', back_populates='organizations')
    activities = relationship(
        'ActivityModel', secondary=organization_activity, back_populates='organizations'
    )

    # Индексы для оптимизации поиска
    __table_args__ = (
        # Индекс для поиска по названию (для ILIKE запросов)
        Index('idx_organizations_name_search', 'name'),
        # Индекс для поиска по зданию
        Index('idx_organizations_building_id', 'building_id'),
    )

    def to_domain(self) -> Organization:
        return Organization(
            id=self.id,
            name=self.name,
            phone_numbers=self.phone_numbers.split(',') if self.phone_numbers else [],
            building_id=self.building_id,
            activity_ids=[a.id for a in self.activities],
        )

    @classmethod
    def from_domain(cls, org: Organization) -> 'OrganizationModel':
        return cls(
            id=org.id,
            name=org.name,
            phone_numbers=','.join(org.phone_numbers),
            building_id=org.building_id,
        )
