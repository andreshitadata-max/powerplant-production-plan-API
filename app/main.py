import logging
from app.logging_config import setup_logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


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


def main() -> None:
    pass

if __name__ == "__main__":
    main()