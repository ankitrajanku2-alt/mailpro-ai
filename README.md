# MailPro AI v2

A Hindi/Hinglish-aware corporate email generator using FastAPI and the OpenAI Responses API.

## Requirements
- Python 3.10+
- An OpenAI API key with API billing enabled

## Run locally

1. Extract this project folder.
2. Create and activate a virtual environment:

   **Windows**
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and add your API key:

   ```env
   OPENAI_API_KEY=your_real_api_key
   OPENAI_MODEL=gpt-6.2-astra
   ```

5. Start the server:

   ```bash
   uvicorn main:app --reload
   ```

6. Open http://127.0.0.1:8000

## Security
- Keep `.env` private. Never paste your API key into `index.html`, JavaScript, GitHub, or a public chat.
- `.gitignore` excludes `.env`.
- The browser calls your own `/api/generate` endpoint; the server calls OpenAI.
- Before public deployment, add authentication, rate limiting, HTTPS, and per-user storage.

## API
- `GET /api/health`
- `POST /api/generate`

The API key and model name are configured server-side using environment variables.
