import logging

import httpx

from config import GEMINI_API_BASE_URL, GEMINI_API_KEY, GEMINI_API_REVISION, GEMINI_MODEL, REQUEST_TIMEOUT_SECONDS, is_valid_api_key

logger = logging.getLogger("recipe_image_api.gemini")


class GeminiServiceError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def build_food_prompt(recipe_name: str, ingredients: str) -> str:
    return (
        f'Create one photorealistic, appetizing food photograph of the finished dish named "{recipe_name}". '
        f'The dish should visually reflect these ingredients: {ingredients}. '
        'Serve it on beautiful simple tableware, with natural window light, rich food texture, '
        'tasteful styling, and a clean editorial food photography composition. '
        'No people, lettering, logos, collage, or recipe instructions. Return an image.'
    )


async def generate_recipe_image(
    recipe_name: str,
    ingredients: str,
    api_key: str | None = None,
    client: httpx.AsyncClient | None = None,
) -> str:
    active_key = (api_key if api_key is not None else GEMINI_API_KEY).strip()
    if not is_valid_api_key(active_key):
        raise GeminiServiceError(503, "Set GEMINI_API_KEY in backend/.env and restart FastAPI.")

    async def send_request(http_client: httpx.AsyncClient) -> httpx.Response:
        return await http_client.post(
            f"{GEMINI_API_BASE_URL}/interactions",
            headers={"x-goog-api-key": active_key, "Api-Revision": GEMINI_API_REVISION},
            json={
                "model": GEMINI_MODEL,
                "input": [{"type": "text", "text": build_food_prompt(recipe_name, ingredients)}],
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

    try:
        if client is None:
            async with httpx.AsyncClient() as http_client:
                response = await send_request(http_client)
        else:
            response = await send_request(client)
    except httpx.TimeoutException as exc:
        raise GeminiServiceError(502, "Image generation timed out. Please try again.") from exc
    except httpx.RequestError as exc:
        raise GeminiServiceError(502, "Could not reach Gemini. Check your connection and try again.") from exc

    if not response.is_success:
        upstream_status = response.status_code
        logger.warning("Gemini image request returned HTTP %d", upstream_status)
        if upstream_status == 429:
            raise GeminiServiceError(429, "Gemini is busy or your image quota is exhausted. Please try again later.")
        if upstream_status in (401, 403) or (
            upstream_status == 400 and "API_KEY_INVALID" in response.text
        ):
            raise GeminiServiceError(upstream_status, "Gemini rejected the request. Check your API key and image model access.")
        if upstream_status == 404:
            raise GeminiServiceError(502, "The configured Gemini image model is unavailable. Check GEMINI_MODEL and project access.")
        if upstream_status == 400:
            raise GeminiServiceError(400, "Gemini could not generate this image. Try a different recipe description.")
        raise GeminiServiceError(502, "Gemini could not generate an image right now. Please try again.")

    try:
        for step in response.json().get("steps") or []:
            for block in step.get("content") or []:
                image = block.get("data")
                if block.get("type") == "image" and isinstance(image, str) and image:
                    mime_type = block.get("mime_type")
                    if mime_type not in ("image/jpeg", "image/webp"):
                        mime_type = "image/png"
                    return f"data:{mime_type};base64,{image}"
    except (ValueError, AttributeError, TypeError) as exc:
        raise GeminiServiceError(502, "Gemini returned an invalid image response. Please try again.") from exc
    raise GeminiServiceError(502, "Gemini returned no image. Please try again.")
