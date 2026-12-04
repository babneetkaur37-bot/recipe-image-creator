from typing import Optional
from pydantic import BaseModel, Field, field_validator


class GenerateImageRequest(BaseModel):
    recipeName: str = Field(
        ...,
        description="Name of the recipe (1-120 characters)",
        examples=["Creamy tomato pasta"],
    )
    ingredients: str = Field(
        ...,
        description="List of ingredients (1-1500 characters)",
        examples=["Tomatoes, garlic, basil, cream, parmesan, pasta"],
    )

    @field_validator("recipeName", mode="before")
    @classmethod
    def validate_recipe_name(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Recipe name must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Recipe name cannot be empty.")
        if len(cleaned) > 120:
            raise ValueError("Recipe name must be 120 characters or fewer.")
        return cleaned

    @field_validator("ingredients", mode="before")
    @classmethod
    def validate_ingredients(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Ingredients must be a string.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Ingredients cannot be empty.")
        if len(cleaned) > 1500:
            raise ValueError("Ingredients must be 1500 characters or fewer.")
        return cleaned


class GenerateImageResponse(BaseModel):
    image: str = Field(
        ...,
        description="Base64 data URI for the generated image",
        examples=["data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."],
    )


class ErrorResponse(BaseModel):
    error: str = Field(
        ...,
        description="Error description message",
        examples=["Enter a recipe name and ingredients within the allowed lengths."],
    )


class HealthResponse(BaseModel):
    status: str = Field(default="ok", examples=["ok"])
    service: str = Field(default="recipe-image-api", examples=["recipe-image-api"])
    gemini_key_configured: bool = Field(default=False)
