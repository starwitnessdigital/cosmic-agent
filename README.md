# Cosmic Agent ✨

An AI-powered astrology and wellness product built with the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) and the [Star Witness API](https://star-witness-api-production.up.railway.app).

Cosmic Agent — named Celeste — gives conversational, personalized astrology readings via a beautiful web chat interface. It also ships a landing page, Stripe/Gumroad payment integration, per-user session management, and a daily horoscope content pipeline for email/SMS/push delivery.

---

## What's included

| Layer | What it does |
|---|---|
| **Landing page** (`web/index.html`) | Dark-theme marketing page — "Ask the Stars" hero, sample readings, $9.99/mo pricing, payment CTA |
| **Chat interface** (`web/chat.html`) | Animated star-field dark-theme chat UI with typing indicator, conversation history, and starter prompts |
| **FastAPI server** (`server.py`) | Serves the web UI, wraps the agent with a REST API, manages sessions, exposes the daily content endpoint |
| **Session management** (`cosmic_agent/sessions.py`) | In-memory per-user conversation history — pass `session_id` between requests to maintain context |
| **Daily content pipeline** (`cosmic_agent/daily.py`) | Generates horoscope blurbs for all 12 signs in parallel — ready for email/SMS/push delivery |
| **Agent core** (`cosmic_agent/`) | Celeste — Claude Opus 4.6 + 13 Star Witness API tools |

---

## Quick start

### 1. Clone and install

```bash
git clone https://github.com/starwitnessdigital/cosmic-agent.git
cd cosmic-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — add ANTHROPIC_API_KEY, STAR_WITNESS_API_KEY, and PAYMENT_LINK
```

Key variables:

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Your [Anthropic API key](https://console.anthropic.com/) |
| `STAR_WITNESS_API_KEY` | Yes | Star Witness API key (demo keys in `.env.example`) |
| `PAYMENT_LINK` | Yes | Stripe or Gumroad checkout URL for $9.99/mo plan |
| `STAR_WITNESS_BASE_URL` | No | Override API base URL (defaults to production Railway URL) |
| `PORT` | No | Server port (default: `8000`) |

### 3. Run the server

```bash
python server.py
# or: uvicorn server:app --reload
```

Then visit:
- **Landing page:** `http://localhost:8000/`
- **Chat:** `http://localhost:8000/chat`

### 4. Run the CLI demo (no server needed)

```bash
python demo.py
python demo.py "What's my horoscope? I'm a Scorpio."
```

---

## REST API

### Chat

**`POST /api/chat`**

Send a message to Celeste. Include `session_id` from a previous response to maintain conversation history.

```json
// Request
{ "message": "What's my horoscope? I'm a Scorpio.", "session_id": null }

// Response
{ "reply": "The stars have a lot to say for Scorpio today...", "session_id": "uuid" }
```

### Sessions

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/sessions` | Create a new session |
| `GET` | `/api/sessions/{id}/history` | Get full message history |
| `DELETE` | `/api/sessions/{id}` | Clear history (keeps session alive) |

### Daily content pipeline

**`GET /api/daily-content?date=2026-04-08`**

Generates horoscope blurbs for all 12 zodiac signs — suitable for email, SMS, or push notification delivery.

```json
{
  "date": "2026-04-08",
  "generated_at": "2026-04-08T07:00:00+00:00",
  "signs": {
    "aries": "Mars energizes your ambitions today...",
    "taurus": "Venus draws beauty into focus...",
    "...": "..."
  }
}
```

Run it standalone:

```bash
python -m cosmic_agent.daily
```

### Config

**`GET /api/config`** — returns `{ "payment_link": "..." }` for the frontend.

---

## Payments

Set `PAYMENT_LINK` in `.env` to your Stripe or Gumroad checkout URL. The frontend fetches this at load time and wires it to the CTA buttons automatically.

**Stripe:**
1. Create a recurring product at $9.99/mo in your [Stripe Dashboard](https://dashboard.stripe.com/)
2. Generate a Payment Link and set it as `PAYMENT_LINK`

**Gumroad:**
1. Create a subscription product at `$9.99/mo`
2. Set `PAYMENT_LINK=https://yourstore.gumroad.com/l/cosmic-agent`

---

## Deployment

### Railway (recommended)

```bash
railway up
railway variables set ANTHROPIC_API_KEY=... STAR_WITNESS_API_KEY=... PAYMENT_LINK=...
```

Add a `Procfile`:
```
web: python server.py
```

### Render

1. Connect this repo in your Render dashboard
2. Build command: `pip install -r requirements.txt`
3. Start command: `python server.py`
4. Set env vars in the Render dashboard

### Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["python", "server.py"]
```

```bash
docker build -t cosmic-agent .
docker run -p 8000:8000 --env-file .env cosmic-agent
```

---

## Pricing

**$9.99/mo** — one plan, everything included:

- Unlimited conversations with Celeste
- Daily horoscopes for all 12 signs
- Full tarot spreads (6 types)
- Birth chart & compatibility readings
- Moon phase & retrograde tracker
- Crystal & chakra guidance
- Numerology (Life Path + full reading)
- Daily push notification horoscope blurbs

---

## Project structure

```
cosmic-agent/
├── server.py                    # FastAPI server — web UI + REST API
├── demo.py                      # CLI demo — run standalone
├── requirements.txt
├── .env.example
├── web/
│   ├── index.html               # Landing page (dark theme, constellation bg)
│   └── chat.html                # Chat interface (bubbles, typing indicator)
└── cosmic_agent/
    ├── __init__.py
    ├── agent.py                 # System prompt + ClaudeAgentOptions
    ├── api.py                   # Star Witness HTTP client (BASE_URL via env)
    ├── tools.py                 # 13 MCP tool definitions
    ├── sessions.py              # Per-user conversation history store
    └── daily.py                 # Daily horoscope blurb generator (all 12 signs)
```

---

## Agent capabilities

| Tool | API endpoint |
|---|---|
| `get_horoscope` | `GET /v1/daily-horoscope` |
| `get_moon_phase` | `GET /v1/moon-phase` |
| `check_retrograde` | `GET /v1/retrograde` |
| `get_birth_chart` | `GET /v1/birth-chart` |
| `get_compatibility` | `GET /v1/compatibility` |
| `get_tarot_reading` | `GET /v1/tarot/reading` |
| `draw_tarot_cards` | `GET /v1/tarot/draw` |
| `get_life_path_number` | `GET /v1/numerology/life-path` |
| `get_full_numerology_reading` | `GET /v1/numerology/full-reading` |
| `get_crystals_for_sign` | `GET /v1/crystals/by-zodiac/{sign}` |
| `get_crystals_for_chakra` | `GET /v1/crystals/by-chakra/{chakra}` |
| `get_random_crystal` | `GET /v1/crystals/random` |
| `get_chakra_practices` | `GET /v1/chakras/{chakra}/practices` |

---

## Star Witness API

- **Base URL:** `https://star-witness-api-production.up.railway.app` (override via `STAR_WITNESS_BASE_URL`)
- **OpenAPI spec:** `https://star-witness-api-production.up.railway.app/v1/openapi`
- **Auth:** `X-API-Key` header
- **Get a key:** `admin@hintofintellect.com`

---

## License

MIT
