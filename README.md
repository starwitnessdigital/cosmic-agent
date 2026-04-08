# Cosmic Agent ✨

An AI-powered astrology and wellness advisor built with the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) and the [Star Witness API](https://star-witness-api-production.up.railway.app).

Cosmic Agent — named Celeste — gives conversational, personalized astrology readings by combining Claude's reasoning with real-time data from the Star Witness API: horoscopes, tarot, numerology, moon phases, retrograde periods, birth charts, crystals, and chakra practices.

---

## Features

| Capability | What it does |
|---|---|
| Daily horoscopes | Personalized reading for any of the 12 signs |
| Moon phase | Current phase, illumination, zodiac sign, next full/new moon |
| Retrograde tracker | Live retrograde status for any planet |
| Birth chart | Full natal chart — Sun/Moon/Rising, houses, aspects |
| Compatibility | Deep synastry reading between two birth charts |
| Tarot | Six spread types (single, three-card, Celtic cross, love, career, mind-body-spirit) |
| Numerology | Life Path, Expression, Soul Urge, and Personality numbers |
| Crystals | Recommendations by zodiac sign, chakra, or a random pull |
| Chakra practices | Healing practices, affirmations, and lifestyle guidance by chakra |

---

## Quick start

### 1. Clone and install dependencies

```bash
git clone https://github.com/hintofintellect/cosmic-agent.git
cd cosmic-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
# Edit .env and add your keys
```

You need two keys:

- **`ANTHROPIC_API_KEY`** — your [Anthropic API key](https://console.anthropic.com/)
- **`STAR_WITNESS_API_KEY`** — your Star Witness API key (email `admin@hintofintellect.com` for a production key; demo keys are included in `.env.example`)

### 3. Run the interactive demo

```bash
python demo.py
```

Or ask a single question directly:

```bash
python demo.py "What's my horoscope today? I'm a Scorpio."
python demo.py "Is Mercury in retrograde?"
python demo.py "Pull me a three-card tarot reading."
```

---

## Example conversation

```
You: What's my horoscope today? I'm a Gemini.

🌙 Celeste: The stars have a lot to say for Gemini today! Your ruling planet Mercury
is sharpening your communication gifts — this is an excellent day to have that
conversation you've been putting off, or to put your ideas in writing...

You: Pull me a tarot card.

🌙 Celeste: I drew The Star for you — a card of hope, renewal, and cosmic alignment.
After any period of difficulty, The Star arrives to remind you that the universe
has not forgotten you...

You: What crystals should I work with as a Pisces?

🌙 Celeste: As a Pisces, you're naturally attuned to the watery, intuitive realm,
and your crystals reflect that beautifully. Aquamarine is your signature stone —
it amplifies your psychic sensitivity while keeping you grounded...
```

---

## Project structure

```
cosmic-agent/
├── demo.py                  # Interactive demo — start here
├── requirements.txt
├── .env.example
├── cosmic_agent/
│   ├── __init__.py
│   ├── api.py               # Star Witness API HTTP client
│   ├── tools.py             # MCP tool definitions (13 tools)
│   └── agent.py             # System prompt + agent configuration
└── README.md
```

---

## Using in your own project

```python
import anyio
import os
from dotenv import load_dotenv
from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock
from cosmic_agent.agent import create_agent_options

load_dotenv()

async def ask_celeste(question: str) -> str:
    options = create_agent_options()
    response_parts = []
    async with ClaudeSDKClient(options=options) as client:
        await client.query(question)
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        response_parts.append(block.text)
    return "".join(response_parts)

answer = anyio.run(ask_celeste, "What's the moon phase tonight?")
print(answer)
```

---

## Available tools

The agent has access to 13 tools backed by the Star Witness API:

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

- **Base URL:** `https://star-witness-api-production.up.railway.app`
- **OpenAPI spec:** `https://star-witness-api-production.up.railway.app/v1/openapi`
- **Auth:** `X-API-Key` header
- **Get a key:** `admin@hintofintellect.com`

---

## License

MIT
