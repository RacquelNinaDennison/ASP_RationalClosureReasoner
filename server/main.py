from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from RationalClosureController import router
import logging
from datetime import datetime


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Rational Closure ASP API",
    description="A robust API for computing Rational Closure using Answer Set Programming (ASP)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "0.0.0.0"]
)

from RationalClosureService import RationalClosureError


@app.exception_handler(RationalClosureError)
async def rational_closure_exception_handler(request: Request, exc: RationalClosureError):
    logger.error(f"Rational closure error: {exc}")
    return JSONResponse(
        status_code=400,
        content={
            "error": str(exc),
            "detail": "A rational closure computation error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception handler caught: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to the Rational Closure ASP API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/rational-closure/health",
            "generate_base_rank": "/rational-closure/generate-base-rank",
            "ask_query": "/rational-closure/ask-query",
        },

    }


app.include_router(router, prefix="/rational-closure", tags=["rational-closure"])


@app.on_event("startup")
async def startup_event():
    logger.info("Starting Rational Closure ASP API...")
    logger.info("API is ready to handle requests")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Rational Closure ASP API...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
