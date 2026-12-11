import logging
from app.logging_config import setup_logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from fastapi import HTTPException
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError

from app.schema_validation import ProductionRequest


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


@app.post("/productionplan")
def production_plan(payload: ProductionRequest):
    raise HTTPException(status_code=501, detail="Not implemented yet")


def main() -> None:
    pass

if __name__ == "__main__":
    main()