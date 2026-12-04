# Recipe Image Generator - Python API

A FastAPI backend for generating photorealistic food images from recipe names and ingredients using Gemini.

## Features

- **FastAPI Endpoint**: `POST /api/generate-image` (and alias `POST /generate-image`)
- **Pydantic Validation**: Validates recipe name (1–120 chars) and ingredients (1–1500 chars)
- **Automatic CORS**: Configured to allow seamless requests from Angular or any client
- **Interactive Documentation**: Swagger UI at `/docs` and ReDoc at `/redoc`
- **CLI Utility**: Generate images directly from your terminal using `generate_image_cli.py`
- **Comprehensive Test Suite**: Unit and integration tests covering validation, timeouts, upstream error handling, and success scenarios

## Project Structure

```text
backend/
├── main.py                 # FastAPI application and route handlers
├── gemini_service.py       # Gemini image requests and response parsing
├── config.py               # Settings and environment loader
├── schemas.py              # Pydantic request and response schemas
├── generate_image_cli.py   # CLI tool to generate images directly
├── requirements.txt        # Python package dependencies
├── .env.example            # Environment variables template
├── pytest.ini             # Pytest configuration
└── tests/
    └── test_api.py         # Automated test suite
```

## Setup & Running

### 1. Set up Virtual Environment and Install Dependencies

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

*(Or using `uv`: `uv venv .venv && uv pip install -r requirements.txt`)*

### 2. Configure Environment

Create `.env` from the template if you do not already have one:

```bash
cp -n .env.example .env
```

Set `GEMINI_API_KEY` in `backend/.env` using a [Gemini API key](https://aistudio.google.com/app/apikey).

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

The default image model is `gemini-3.1-flash-image`. Set `GEMINI_MODEL` to change it.

### 3. Start the Server

```bash
# Run using uvicorn directly:
uvicorn main:app --host 127.0.0.1 --port 8000

# Or execute main.py:
python main.py
```

The API will be available at:
- **API URL**: `http://localhost:8000`
- **Swagger Docs**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/health`

### 4. Running the Angular Frontend with the Python Backend

In the `recipe-image-generator` directory:

```bash
npm start
```

Open `http://localhost:4200`. The browser sends image requests directly to `http://127.0.0.1:8000/api/generate-image`. Keep FastAPI running while using the frontend.

### 5. Running the CLI Script

You can also generate an image directly from your command line:

```bash
python generate_image_cli.py "Creamy Tomato Pasta" "Tomatoes, garlic, basil, cream, parmesan, pasta" -o pasta.png
```

### 6. Running Tests

```bash
pytest backend/tests -v
```
