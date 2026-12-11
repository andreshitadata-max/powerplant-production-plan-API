import math
from itertools import product

from app.schema_validation import Fuels, PowerPlant, ProductionRequest

MAX_PLANTS = 20  # limit for the number of powerplants to avoid combinatorial explosion


class ProductionPlanError(Exception):
    """The request is valid but no production plan can be computed."""


def _unit(plant: PowerPlant, fuels: Fuels) -> tuple[str, int, int, float]:
    """Return (name, min, max, cost), with power in tenths of MW."""
    if plant.type == "windturbine":
        # On or off: when on, it produces what the wind allows
        power = math.floor(plant.pmax * fuels.wind / 10 + 1e-9)
        return plant.name, power, power, 0.0

    if plant.type == "gasfired":
            cost = fuels.gas / plant.efficiency
    else:
        cost = fuels.kerosine / plant.efficiency

    low = math.ceil(plant.pmin * 10 - 1e-9)
    high = math.floor(plant.pmax * 10 + 1e-9)
    return plant.name, low, high, cost


def production_plan(request: ProductionRequest) -> list[dict]:
    if len(request.powerplants) > MAX_PLANTS:
        raise ProductionPlanError(f"At most {MAX_PLANTS} powerplants are supported")

    load = round(request.load * 10)
    if abs(request.load * 10 - load) > 1e-6:
        raise ProductionPlanError("Load must be a multiple of 0.1")

    # Merit order: cheapest first
    units = [_unit(p, request.fuels) for p in request.powerplants]
    units.sort(key=lambda u: u[3])

    best_cost, best_plan = math.inf, None

    for on in product((True, False), repeat=len(units)):
        active = [i for i, is_on in enumerate(on) if is_on]
        if any(units[i][1] > units[i][2] for i in active):
            continue
        if not sum(units[i][1] for i in active) <= load <= sum(units[i][2] for i in active):
            continue

        # Start at the minimum, then fill in merit order
        plan = [units[i][1] if is_on else 0 for i, is_on in enumerate(on)]
        remaining = load - sum(plan)
        for i in active:
            extra = min(remaining, units[i][2] - units[i][1])
            plan[i] += extra
            remaining -= extra

        cost = sum(p * u[3] for p, u in zip(plan, units))
        if cost < best_cost:
            best_cost, best_plan = cost, plan

    if best_plan is None:
        raise ProductionPlanError("The load cannot be met with these powerplants")

    return [{"name": u[0], "p": p / 10} for u, p in zip(units, best_plan)]