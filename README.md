# Recipe Studio

Recipe Studio turns a recipe name and ingredient list into a downloadable food image. Enter your own recipe or pick a suggestion such as *Creamy tomato pasta*, then select **Generate recipe image**. The app displays the result and lets you download it.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | Angular 21, TypeScript, HTML, SCSS |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Image generation | Google Gemini Interactions API with `gemini-3.1-flash-image` |
| API requests and configuration | Browser Fetch API, Python `httpx`, `python-dotenv` |
| Tests | Vitest and pytest |

## How it was built

1. The Angular form captures the recipe name and ingredients. The component sends them as JSON to `POST http://127.0.0.1:8000/api/generate-image` and shows the loading or error state.
2. FastAPI validates the request with Pydantic. The Python image service builds a food photography prompt from the recipe and calls Gemini using the API key stored on the backend.
3. FastAPI converts the returned image into a base64 image data URL and sends it back as `{ "image": "data:image/png;base64,…" }`. Angular uses that URL for the preview and download.

| File or folder | Purpose |
| --- | --- |
| [`recipe-image-generator/src/app/`](recipe-image-generator/src/app/) | Recipe form, suggestions, API request, preview, and download |
| [`backend/main.py`](backend/main.py) | FastAPI routes, health check, and error responses |
| [`backend/schemas.py`](backend/schemas.py) | Validation rules and response types |
| [`backend/gemini_service.py`](backend/gemini_service.py) | Prompt creation, Gemini API calls, and image parsing |
| [`backend/.env.example`](backend/.env.example) | Template for local backend configuration |

## Run locally

These commands use macOS Terminal. Install Python 3.12, Node.js 22.12 or later in the 22.x series with npm, and Git. Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/app/apikey).

If you already have the project on your computer, open its root folder and go to step 1. To get it from GitHub, substitute your repository URL in the clone command:

```bash
git clone https://github.com/YOUR-USERNAME/recipe-image-creator.git
cd recipe-image-creator
```

### 1. Set up the Python backend

From the project root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Open `backend/.env` in your editor and replace the `GEMINI_API_KEY` placeholder with your actual key. The default model is already set in the template.

```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.1-flash-image
```

### 2. Start FastAPI

In the same terminal, inside `backend`:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Keep this terminal open. Visit the [health endpoint](http://127.0.0.1:8000/health) and check for `"gemini_key_configured": true`. This confirms that FastAPI loaded a key. The [interactive API docs](http://127.0.0.1:8000/docs) are available while the server runs.

### 3. Start Angular

Open a second terminal, return to the project root, and run:

```bash
cd recipe-image-generator
npm ci
npm start
```

Open [Recipe Studio](http://localhost:4200). Select a sample recipe or enter your own, generate an image, then download it from the preview. Keep both terminals open while using the app.

## Troubleshooting

| What you see | What to check |
| --- | --- |
| `ERR_CONNECTION_REFUSED` or “Could not reach the Python API” | Start FastAPI on port `8000` and open `/health` to verify it is reachable. |
| HTTP `503` or `"gemini_key_configured": false` | Check `GEMINI_API_KEY` in `backend/.env`, then stop FastAPI with `Ctrl+C` and start it again. |
| HTTP `429` | Check the Gemini project's usage and quota. Retry after the limit resets. |

## Run the tests

Run the backend tests from `backend` and the frontend tests from `recipe-image-generator`. The tests mock image generation and can run without a live Gemini request.

```bash
# In backend/
./.venv/bin/python -m pytest -q

# In recipe-image-generator/
npm test -- --watch=false
```

## Upload to GitHub

1. On GitHub, create an empty repository named `recipe-image-creator`. Choose the visibility you want. Leave the README, `.gitignore`, and license options unchecked so the first push uses the files from your computer.
2. In Terminal, go to the project root, which contains both `backend` and `recipe-image-generator`. Initialize Git and review the staged files:

   ```bash
   git init -b main
   git add .
   git diff --cached --name-only
   ```

   The staged files should include this README, the source code, and `backend/.env.example`. Keep `backend/.env`, `recipe-image-generator/.env`, and all actual API keys local. The `.gitignore` also excludes dependencies, caches, and build output.

3. Replace `YOUR-USERNAME` with your GitHub username, or paste the HTTPS URL from your new repository. Commit and push:

   ```bash
   git commit -m "Initial commit for Recipe Studio"
   git remote add origin https://github.com/YOUR-USERNAME/recipe-image-creator.git
   git push -u origin main
   ```

4. Refresh the repository page. GitHub displays this README on the front page. To run the app from a fresh clone, follow the local setup above and create your own `backend/.env`.

[GitHub guide to uploading a local project](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github?platform=mac)
