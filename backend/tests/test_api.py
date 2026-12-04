import json
import pytest
from unittest.mock import AsyncMock, patch
import httpx
from fastapi.testclient import TestClient

import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from main import app
import gemini_service
from gemini_service import GeminiServiceError, generate_recipe_image


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "recipe-image-api"
    assert "gemini_key_configured" in data


def test_root_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "endpoints" in data


def test_validation_empty_body(client):
    response = client.post("/api/generate-image", json={})
    assert response.status_code == 400
    assert response.json() == {
        "error": "Enter a recipe name and ingredients within the allowed lengths."
    }


def test_validation_missing_ingredients(client):
    response = client.post(
        "/api/generate-image",
        json={"recipeName": "Creamy tomato pasta"},
    )
    assert response.status_code == 400
    assert response.json() == {
        "error": "Enter a recipe name and ingredients within the allowed lengths."
    }


def test_validation_recipe_name_too_long(client):
    response = client.post(
        "/api/generate-image",
        json={"recipeName": "A" * 121, "ingredients": "Pasta, salt"},
    )
    assert response.status_code == 400
    assert response.json() == {
        "error": "Enter a recipe name and ingredients within the allowed lengths."
    }


def test_validation_ingredients_too_long(client):
    response = client.post(
        "/api/generate-image",
        json={"recipeName": "Pasta", "ingredients": "A" * 1501},
    )
    assert response.status_code == 400
    assert response.json() == {
        "error": "Enter a recipe name and ingredients within the allowed lengths."
    }


@pytest.mark.parametrize("api_key", ["", "your_gemini_api_key_here"])
def test_missing_or_dummy_api_key(client, monkeypatch, api_key):
    monkeypatch.setattr(gemini_service, "GEMINI_API_KEY", api_key)
    response = client.post(
        "/api/generate-image",
        json={"recipeName": "Pasta", "ingredients": "Tomatoes, basil"},
    )
    assert response.status_code == 503
    assert response.json() == {
        "error": "Set GEMINI_API_KEY in backend/.env and restart FastAPI."
    }


@patch("main.generate_recipe_image")
def test_successful_image_generation(mock_generate, client):
    fake_image = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    mock_generate.return_value = fake_image

    response = client.post(
        "/api/generate-image",
        json={"recipeName": "Creamy tomato pasta", "ingredients": "Tomatoes, garlic, basil, cream, pasta"},
    )
    assert response.status_code == 200
    assert response.json() == {"image": fake_image}


@patch("main.generate_recipe_image")
def test_alias_endpoint(mock_generate, client):
    fake_image = "data:image/webp;base64,UklGRkAAAABXRUJQVlA4..."
    mock_generate.return_value = fake_image

    response = client.post(
        "/generate-image",
        json={"recipeName": "Berry bowl", "ingredients": "Yogurt, berries"},
    )
    assert response.status_code == 200
    assert response.json() == {"image": fake_image}


@pytest.mark.asyncio
async def test_gemini_service_success_parsing():
    def gemini_response(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert str(request.url) == f"{gemini_service.GEMINI_API_BASE_URL}/interactions"
        assert request.headers["x-goog-api-key"] == "valid_test_api_key"
        payload = json.loads(request.content)
        assert payload["model"] == gemini_service.GEMINI_MODEL
        assert payload["input"][0]["type"] == "text"
        assert "Chocolate Cake" in payload["input"][0]["text"]
        assert "Cocoa, flour, sugar, eggs" in payload["input"][0]["text"]
        return httpx.Response(200, json={"steps": [{"type": "model_output", "content": [{"type": "image", "data": "samplebase64data", "mime_type": "image/jpeg"}]}]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(gemini_response)) as client:
        result = await generate_recipe_image(
            recipe_name="Chocolate Cake",
            ingredients="Cocoa, flour, sugar, eggs",
            api_key="valid_test_api_key",
            client=client,
        )
    assert result == "data:image/jpeg;base64,samplebase64data"


@pytest.mark.asyncio
async def test_gemini_service_quota_error():
    mock_resp = httpx.Response(
        status_code=429,
        json={"error": {"message": "Resource exhausted"}},
        request=httpx.Request("POST", "http://test"),
    )
    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_resp

    with pytest.raises(GeminiServiceError) as exc_info:
        await generate_recipe_image(
            recipe_name="Salad",
            ingredients="Lettuce",
            api_key="valid_test_api_key_12345",
            client=mock_client,
        )
    assert exc_info.value.status_code == 429
    assert "quota is exhausted" in exc_info.value.message


@pytest.mark.asyncio
async def test_gemini_service_auth_rejection():
    mock_resp = httpx.Response(
        status_code=403,
        json={"error": {"message": "API key not valid"}},
        request=httpx.Request("POST", "http://test"),
    )
    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_resp

    with pytest.raises(GeminiServiceError) as exc_info:
        await generate_recipe_image(
            recipe_name="Salad",
            ingredients="Lettuce",
            api_key="invalid_key",
            client=mock_client,
        )
    assert exc_info.value.status_code == 403
    assert "rejected" in exc_info.value.message


@pytest.mark.asyncio
async def test_gemini_service_empty_image():
    mock_resp = httpx.Response(
        status_code=200,
        json={"steps": []},
        request=httpx.Request("POST", "http://test"),
    )
    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.return_value = mock_resp

    with pytest.raises(GeminiServiceError) as exc_info:
        await generate_recipe_image(
            recipe_name="Salad",
            ingredients="Lettuce",
            api_key="valid_key",
            client=mock_client,
        )
    assert exc_info.value.status_code == 502
    assert "returned no image" in exc_info.value.message


@pytest.mark.asyncio
async def test_gemini_service_timeout():
    mock_client = AsyncMock(spec=httpx.AsyncClient)
    mock_client.post.side_effect = httpx.TimeoutException("Timeout")

    with pytest.raises(GeminiServiceError) as exc_info:
        await generate_recipe_image(
            recipe_name="Salad",
            ingredients="Lettuce",
            api_key="valid_key",
            client=mock_client,
        )
    assert exc_info.value.status_code == 502
    assert "timed out" in exc_info.value.message
