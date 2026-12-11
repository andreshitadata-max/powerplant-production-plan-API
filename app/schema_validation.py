from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator


class Fuels(BaseModel):
    # alias: las claves del JSON tienen símbolos no válidos en Python
    gas: float = Field(alias="gas(euro/MWh)", ge=0)
    kerosine: float = Field(alias="kerosine(euro/MWh)", ge=0)
    co2: float = Field(alias="co2(euro/ton)", ge=0)
    wind: float = Field(alias="wind(%)", ge=0, le=100)


class PowerPlant(BaseModel):
    name: str
    type: Literal["gasfired", "turbojet", "windturbine"]
    efficiency: float = Field(gt=0, le=1)  # gt=0 evita dividir por cero
    pmin: float = Field(ge=0)
    pmax: float = Field(ge=0)

    @model_validator(mode="after")
    def check_limits(self) -> Self:
        if self.pmin > self.pmax:
            raise ValueError("pmin cannot be greater than pmax")
        return self


class ProductionRequest(BaseModel):
    load: float = Field(ge=0)
    fuels: Fuels
    powerplants: list[PowerPlant]


class PlantProduction(BaseModel):
    name: str
    p: float