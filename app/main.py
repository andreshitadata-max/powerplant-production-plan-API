import logging

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.logging_config import setup_logging
from app.power_calculator import ProductionPlanError, production_plan
from app.schema_validation import PlantProduction, ProductionRequest

setup_logging()
logger = logging.getLogger(__name__)
app = FastAPI(title="Production Plan API")


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        "Unhandled error on %s %s",
        request.method,
        request.url.path,
        exc_info=exc,
    )
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    errors = [{"loc": e["loc"], "msg": e["msg"]} for e in exc.errors()]
    logger.warning("Invalid request on %s: %s", request.url.path, errors)
    return await request_validation_exception_handler(request, exc)  # respond 422


@app.exception_handler(ProductionPlanError)
async def plan_error(request: Request, exc: ProductionPlanError) -> JSONResponse:
    logger.error("Production plan failed: %s", exc)
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.post("/productionplan", response_model=list[PlantProduction])
def productionplan(payload: ProductionRequest):
    return production_plan(payload)


def main() -> None:
    pass

if __name__ == "__main__":
    main()