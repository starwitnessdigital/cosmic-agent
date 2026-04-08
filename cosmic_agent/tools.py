"""Star Witness API tools for the Cosmic Agent.

Each tool wraps one or more Star Witness API endpoints and returns
results in MCP tool-result format: {"content": [{"type": "text", "text": ...}]}.
"""

import json
from claude_agent_sdk import tool
from .api import api_get

ZODIAC_SIGNS = [
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces",
]

CHAKRAS = [
    "root", "sacral", "solar-plexus", "heart", "throat", "third-eye", "crown",
]

PLANETS = [
    "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto",
]

TAROT_SPREADS = [
    "single", "three-card", "celtic-cross", "love", "career", "mind-body-spirit",
]


def _ok(data: dict | list | str) -> dict:
    """Wrap data in MCP tool result format."""
    text = data if isinstance(data, str) else json.dumps(data, indent=2)
    return {"content": [{"type": "text", "text": text}]}


def _err(message: str) -> dict:
    """Wrap an error message in MCP tool result format."""
    return {"content": [{"type": "text", "text": f"Error: {message}"}], "isError": True}


# ---------------------------------------------------------------------------
# Astrology tools
# ---------------------------------------------------------------------------

@tool(
    "get_horoscope",
    "Get the daily horoscope for a zodiac sign. Use when the user asks for their horoscope, "
    "star reading, daily astrology, or what the stars say for their sign.",
    {
        "type": "object",
        "properties": {
            "sign": {
                "type": "string",
                "enum": ZODIAC_SIGNS,
                "description": "The zodiac / sun sign",
            },
            "date": {
                "type": "string",
                "description": "Date in YYYY-MM-DD format (optional, defaults to today)",
            },
        },
        "required": ["sign"],
    },
)
async def get_horoscope(args: dict) -> dict:
    try:
        data = await api_get("/v1/daily-horoscope", {
            "sign": args["sign"],
            "date": args.get("date"),
        })
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_moon_phase",
    "Get the current moon phase, including illumination percentage, the moon's zodiac sign, "
    "ritual suggestions, and the dates of the next full and new moon.",
    {
        "type": "object",
        "properties": {
            "date": {
                "type": "string",
                "description": "Date in YYYY-MM-DD format (optional, defaults to today)",
            },
        },
        "required": [],
    },
)
async def get_moon_phase(args: dict) -> dict:
    try:
        data = await api_get("/v1/moon-phase", {"date": args.get("date")})
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "check_retrograde",
    "Check whether a planet is currently in retrograde, get its retrograde periods for a year, "
    "and learn what this planetary retrograde means. Defaults to Mercury if no planet specified.",
    {
        "type": "object",
        "properties": {
            "planet": {
                "type": "string",
                "enum": PLANETS,
                "description": "The planet to check (default: mercury)",
            },
            "year": {
                "type": "integer",
                "description": "Year to query (default: current year)",
            },
        },
        "required": [],
    },
)
async def check_retrograde(args: dict) -> dict:
    try:
        data = await api_get("/v1/retrograde", {
            "planet": args.get("planet", "mercury"),
            "year": args.get("year"),
        })
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_birth_chart",
    "Calculate a complete natal birth chart including Sun, Moon, and Rising signs, "
    "all planetary positions, houses, and aspects. Requires exact birth date, time, and location. "
    "Ask the user for their birth date (YYYY-MM-DD), birth time (HH:MM in 24-hour format), "
    "and birth city if you don't already have this information.",
    {
        "type": "object",
        "properties": {
            "date": {
                "type": "string",
                "description": "Birth date in YYYY-MM-DD format",
            },
            "time": {
                "type": "string",
                "description": "Birth time in HH:MM (24-hour) format, e.g. 14:30",
            },
            "latitude": {
                "type": "number",
                "description": "Birth location latitude in decimal degrees, e.g. 40.7128 for New York",
            },
            "longitude": {
                "type": "number",
                "description": "Birth location longitude in decimal degrees, e.g. -74.0060 for New York",
            },
            "timezone": {
                "type": "number",
                "description": "UTC offset in hours, e.g. -5 for EST, -8 for PST (default: 0 / UTC)",
            },
        },
        "required": ["date", "time", "latitude", "longitude"],
    },
)
async def get_birth_chart(args: dict) -> dict:
    try:
        data = await api_get("/v1/birth-chart", {
            "date": args["date"],
            "time": args["time"],
            "latitude": args["latitude"],
            "longitude": args["longitude"],
            "timezone": args.get("timezone", 0),
        })
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_compatibility",
    "Calculate deep astrological compatibility (synastry) between two people. Returns an overall "
    "compatibility score, breakdown by Sun/Moon/Venus/Mars, element harmony, and synastry highlights. "
    "Requires birth date, time, and location for both people. Ask the user for these details.",
    {
        "type": "object",
        "properties": {
            "person1_date": {"type": "string", "description": "Person 1 birth date (YYYY-MM-DD)"},
            "person1_time": {"type": "string", "description": "Person 1 birth time (HH:MM, 24-hour)"},
            "person1_lat": {"type": "number", "description": "Person 1 birth latitude"},
            "person1_lon": {"type": "number", "description": "Person 1 birth longitude"},
            "person2_date": {"type": "string", "description": "Person 2 birth date (YYYY-MM-DD)"},
            "person2_time": {"type": "string", "description": "Person 2 birth time (HH:MM, 24-hour)"},
            "person2_lat": {"type": "number", "description": "Person 2 birth latitude"},
            "person2_lon": {"type": "number", "description": "Person 2 birth longitude"},
            "timezone": {
                "type": "number",
                "description": "UTC offset in hours, applies to both (default: 0 / UTC)",
            },
        },
        "required": [
            "person1_date", "person1_time", "person1_lat", "person1_lon",
            "person2_date", "person2_time", "person2_lat", "person2_lon",
        ],
    },
)
async def get_compatibility(args: dict) -> dict:
    try:
        data = await api_get("/v1/compatibility", {
            "person1_date": args["person1_date"],
            "person1_time": args["person1_time"],
            "person1_lat": args["person1_lat"],
            "person1_lon": args["person1_lon"],
            "person2_date": args["person2_date"],
            "person2_time": args["person2_time"],
            "person2_lat": args["person2_lat"],
            "person2_lon": args["person2_lon"],
            "timezone": args.get("timezone", 0),
        })
        return _ok(data)
    except Exception as e:
        return _err(str(e))


# ---------------------------------------------------------------------------
# Tarot tools
# ---------------------------------------------------------------------------

@tool(
    "get_tarot_reading",
    "Perform a tarot card reading using a specific spread. Returns drawn cards with "
    "their meanings, positions, and an overall interpretation of the reading.",
    {
        "type": "object",
        "properties": {
            "spread": {
                "type": "string",
                "enum": TAROT_SPREADS,
                "description": (
                    "The spread layout to use. "
                    "'single' = one card, 'three-card' = past/present/future (default), "
                    "'celtic-cross' = comprehensive 10-card reading, "
                    "'love' = relationship spread, 'career' = career & purpose spread, "
                    "'mind-body-spirit' = holistic wellness spread"
                ),
            },
        },
        "required": [],
    },
)
async def get_tarot_reading(args: dict) -> dict:
    try:
        data = await api_get("/v1/tarot/reading", {
            "spread": args.get("spread", "three-card"),
        })
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "draw_tarot_cards",
    "Draw one or more individual tarot cards from a shuffled deck. Use this when the user "
    "wants to pull a card or cards without a specific spread layout.",
    {
        "type": "object",
        "properties": {
            "count": {
                "type": "integer",
                "minimum": 1,
                "maximum": 10,
                "description": "Number of cards to draw (default: 1)",
            },
        },
        "required": [],
    },
)
async def draw_tarot_cards(args: dict) -> dict:
    try:
        data = await api_get("/v1/tarot/draw", {"count": args.get("count", 1)})
        return _ok(data)
    except Exception as e:
        return _err(str(e))


# ---------------------------------------------------------------------------
# Numerology tools
# ---------------------------------------------------------------------------

@tool(
    "get_life_path_number",
    "Calculate a person's Life Path number from their birth date — the most important "
    "number in numerology, revealing core personality traits and life purpose.",
    {
        "type": "object",
        "properties": {
            "birthdate": {
                "type": "string",
                "description": "Birth date in YYYY-MM-DD format",
            },
        },
        "required": ["birthdate"],
    },
)
async def get_life_path_number(args: dict) -> dict:
    try:
        data = await api_get("/v1/numerology/life-path", {"birthdate": args["birthdate"]})
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_full_numerology_reading",
    "Get a complete numerology reading including Life Path, Expression, Soul Urge, and "
    "Personality numbers. Provide a name for Expression/Soul Urge/Personality numbers, "
    "a birthdate for the Life Path number, or both for the full picture.",
    {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Full birth name (for Expression, Soul Urge, Personality numbers)",
            },
            "birthdate": {
                "type": "string",
                "description": "Birth date in YYYY-MM-DD format (for Life Path number)",
            },
        },
        "required": [],
    },
)
async def get_full_numerology_reading(args: dict) -> dict:
    try:
        data = await api_get("/v1/numerology/full-reading", {
            "name": args.get("name"),
            "birthdate": args.get("birthdate"),
        })
        return _ok(data)
    except Exception as e:
        return _err(str(e))


# ---------------------------------------------------------------------------
# Crystal & chakra tools
# ---------------------------------------------------------------------------

@tool(
    "get_crystals_for_sign",
    "Get crystals associated with a specific zodiac sign, including their properties "
    "and how they support that sign's energy. Use when a user asks what crystals to "
    "carry, work with, or gift based on their sun sign.",
    {
        "type": "object",
        "properties": {
            "sign": {
                "type": "string",
                "enum": ZODIAC_SIGNS,
                "description": "The zodiac sign",
            },
        },
        "required": ["sign"],
    },
)
async def get_crystals_for_sign(args: dict) -> dict:
    try:
        data = await api_get(f"/v1/crystals/by-zodiac/{args['sign']}")
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_crystals_for_chakra",
    "Get crystals associated with a specific chakra for healing and meditation. "
    "Use when the user asks about crystals for a chakra or energy center.",
    {
        "type": "object",
        "properties": {
            "chakra": {
                "type": "string",
                "enum": CHAKRAS,
                "description": "The chakra energy center",
            },
        },
        "required": ["chakra"],
    },
)
async def get_crystals_for_chakra(args: dict) -> dict:
    try:
        data = await api_get(f"/v1/crystals/by-chakra/{args['chakra']}")
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_random_crystal",
    "Draw a random crystal recommendation — like pulling a card from a deck, "
    "but for stones. Use when the user wants to see what crystal energy is calling to them today.",
    {
        "type": "object",
        "properties": {},
        "required": [],
    },
)
async def get_random_crystal(args: dict) -> dict:
    try:
        data = await api_get("/v1/crystals/random")
        return _ok(data)
    except Exception as e:
        return _err(str(e))


@tool(
    "get_chakra_practices",
    "Get healing practices, affirmations, breathwork, yoga poses, dietary suggestions, "
    "and other recommendations for balancing a specific chakra.",
    {
        "type": "object",
        "properties": {
            "chakra": {
                "type": "string",
                "enum": CHAKRAS,
                "description": "The chakra to get healing practices for",
            },
        },
        "required": ["chakra"],
    },
)
async def get_chakra_practices(args: dict) -> dict:
    try:
        data = await api_get(f"/v1/chakras/{args['chakra']}/practices")
        return _ok(data)
    except Exception as e:
        return _err(str(e))


# ---------------------------------------------------------------------------
# Exported tool list
# ---------------------------------------------------------------------------

ASTROLOGY_TOOLS = [
    get_horoscope,
    get_moon_phase,
    check_retrograde,
    get_birth_chart,
    get_compatibility,
    get_tarot_reading,
    draw_tarot_cards,
    get_life_path_number,
    get_full_numerology_reading,
    get_crystals_for_sign,
    get_crystals_for_chakra,
    get_random_crystal,
    get_chakra_practices,
]
