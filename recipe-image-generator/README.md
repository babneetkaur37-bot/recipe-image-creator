# Recipe Studio

Enter a recipe name and ingredients to generate a food image with Gemini. The Angular interface sends requests directly to FastAPI at `http://127.0.0.1:8000/api/generate-image`.

## Setup

1. Follow the [Python backend setup](../backend/README.md), then start FastAPI on port 8000.
2. Install frontend dependencies with `npm install` in this directory.
3. Start Angular with `npm start` and open `http://localhost:4200`.

Set `GEMINI_API_KEY` in `backend/.env` or the Python server environment.

## Production

Run `npm run build`, then `npm run serve:ssr:recipe-image-generator`. The Angular server uses port 4000 by default. For a remote deployment, update the frontend's FastAPI URL to an address reachable from the browser.
