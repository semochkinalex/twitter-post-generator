# twitter-post-generator

Web app that pulls recent text posts from Telegram channels, translates them to English with OpenAI, and labels each post as **about you** (given a short author profile) or a **cross-post candidate** for other channels—with a simple, dark UI.

## What you need

- **Telegram API** credentials from [my.telegram.org](https://my.telegram.org/apps) (`api_id`, `api_hash`)
- A **user session string** (the app uses [Telethon](https://docs.telethon.dev/) with your account so it can read channels you can access; bots cannot read arbitrary channel history)
- An **OpenAI API key** (`OPENAI_API_KEY`)

## Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example ../.env   # or put .env inside backend/
```

Fill in `.env` (repo root or `backend/`):

- `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`
- `OPENAI_API_KEY`
- Optional: `DEFAULT_CHANNELS=@channel1,@channel2` (used when the UI channel list is empty)

### Telegram session string

```bash
cd backend
source .venv/bin/activate
# Set TELEGRAM_API_ID and TELEGRAM_API_HASH in .env first
python scripts/gen_telegram_session.py
```

Copy the printed `TELEGRAM_SESSION_STRING` into `.env`. Use the same account that can **see** the target channels (join public channels; for private channels, that user must be a member).

## Frontend

```bash
cd frontend
npm install
npm run build
```

The API serves the built UI from `frontend/dist` when you run Uvicorn (see below).

**Local development** (hot reload + API proxy):

- Terminal 1: `cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`
- Terminal 2: `cd frontend && npm run dev` → open [http://127.0.0.1:5173](http://127.0.0.1:5173)

**Production-style** (single port after build):

```bash
cd frontend && npm run build
cd ../backend && source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

### Rollup / Vite build on other platforms

This repo pins Rollup `4.27.4` and includes `@rollup/rollup-darwin-arm64` for Apple Silicon. On **Linux x64** or **Windows**, if `npm run build` fails with a missing `@rollup/rollup-*` module, install the matching package for your OS/arch at the same version, for example:

- Linux x64 (glibc): `npm install -D @rollup/rollup-linux-x64-gnu@4.27.4`

## GitHub repository

Create and push (after [GitHub CLI](https://cli.github.com/) login):

```bash
git add -A && git commit -m "Initial commit: Telegram channel digest UI"
gh repo create twitter-post-generator --public --source=. --remote=origin --push
```

Use another name or visibility flags if you prefer.

## Notes

- Only messages with **text** are included (media-only posts are skipped).
- AI model is `gpt-4o-mini` (configurable in `backend/app/ai_service.py`).
- The repository name is historical; the integration is **Telegram**, not Twitter/X.
