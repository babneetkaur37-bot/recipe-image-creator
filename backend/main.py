import logging
import uvicorn
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import (
    HOST,
    PORT,
    is_valid_api_key,
)
from gemini_service import GeminiServiceError, generate_recipe_image
from schemas import (
    ErrorResponse,
    GenerateImageRequest,
    GenerateImageResponse,
    HealthResponse,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("recipe_image_api")

app = FastAPI(
    title="Recipe Image Generator API",
    description="Python API for generating photorealistic recipe images using Gemini",
    version="1.0.0",
)

# Enable CORS for Angular frontend and external clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("Validation error on request %s: %s", request.url.path, exc)
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "Enter a recipe name and ingredients within the allowed lengths."},
    )


@app.exception_handler(GeminiServiceError)
async def gemini_service_exception_handler(request: Request, exc: GeminiServiceError):
    logger.warning("Gemini image error (%d): %s", exc.status_code, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled server exception: %s", exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "An internal server error occurred. Please try again."},
    )


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check endpoint",
    tags=["System"],
)
async def health_check():
    return HealthResponse(
        status="ok",
        service="recipe-image-api",
        gemini_key_configured=is_valid_api_key(),
    )


@app.get("/", summary="API Root", tags=["System"])
async def root():
    return {
        "message": "Recipe Image Studio API is running",
        "health": "/health",
        "docs": "/docs",
        "endpoints": {
            "generate_image": "/api/generate-image",
        },
    }


@app.post(
    "/api/generate-image",
    response_model=GenerateImageResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        429: {"model": ErrorResponse, "description": "Quota exceeded"},
        502: {"model": ErrorResponse, "description": "Gemini upstream error"},
        503: {"model": ErrorResponse, "description": "Missing API key"},
    },
    summary="Generate recipe image",
    tags=["Image Generation"],
)
async def api_generate_image(request: GenerateImageRequest):
    logger.info("Received image generation request for: %s", request.recipeName)
    image_data_uri = await generate_recipe_image(
        recipe_name=request.recipeName,
        ingredients=request.ingredients,
    )
    return GenerateImageResponse(image=image_data_uri)


@app.post(
    "/generate-image",
    response_model=GenerateImageResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        429: {"model": ErrorResponse, "description": "Quota exceeded"},
        502: {"model": ErrorResponse, "description": "Gemini upstream error"},
        503: {"model": ErrorResponse, "description": "Missing API key"},
    },
    summary="Generate recipe image (alias without /api)",
    tags=["Image Generation"],
)
async def generate_image_alias(request: GenerateImageRequest):
    return await api_generate_image(request)


if __name__ == "__main__":
    logger.info("Starting Recipe Image API server at http://%s:%d", HOST, PORT)
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
