from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class SaleIn(BaseModel):
    date: date
    region: str = Field(min_length=1)
    product: str = Field(min_length=1)
    amount: float = Field(ge=0)
    units: int = Field(ge=0)


class SaleOut(SaleIn):
    model_config = ConfigDict(from_attributes=True)

    id: str
