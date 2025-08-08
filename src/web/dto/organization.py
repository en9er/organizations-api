from typing import List

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class OrganizationDTO(BaseModel):
    """
    DTO для представления организации в API.
    """

    id: int = Field(..., validation_alias='_id')
    name: str = Field(..., validation_alias='_name')
    phone_numbers: List[str] = Field(..., validation_alias='_phone_numbers')
    building_id: int = Field(..., validation_alias='_building_id')
    activity_ids: List[int] = Field(..., validation_alias='_activity_ids')

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)
