"""Daily push notification content generator.

Generates a short horoscope blurb for each of the 12 zodiac signs,
suitable for delivery via email, SMS, or push notifications.

Usage:
    import anyio
    from cosmic_agent.daily import generate_daily_content
    content = anyio.run(generate_daily_content)
    for sign, blurb in content["signs"].items():
        print(f"{sign}: {blurb}")
"""

import anyio
from datetime import date, datetime, timezone
from typing import Optional

from claude_agent_sdk import ClaudeSDKClient, AssistantMessage, TextBlock

from .agent import create_agent_options
from .tools import ZODIAC_SIGNS


async def _get_sign_blurb(sign: str, today: str) -> str:
    """Run the agent to produce a push-notification-length horoscope for one sign."""
    prompt = (
        f"Today is {today}. Use the get_horoscope tool to fetch today's reading for "
        f"{sign}, then write a concise push notification blurb — 2 to 3 warm, specific "
        f"sentences. Do not include the sign name or any preamble; just the blurb text."
    )
    options = create_agent_options()
    parts: list[str] = []
    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        parts.append(block.text)
    return "".join(parts).strip()


async def generate_daily_content(date_str: Optional[str] = None) -> dict:
    """Generate horoscope blurbs for all 12 zodiac signs.

    Args:
        date_str: Date in YYYY-MM-DD format. Defaults to today.

    Returns:
        {
            "date": "2026-04-08",
            "generated_at": "<ISO timestamp>",
            "signs": {
                "aries": "Your blurb here...",
                "taurus": "...",
                ...
            }
        }
    """
    today = date_str or date.today().isoformat()
    generated_at = datetime.now(timezone.utc).isoformat()

    sign_blurbs: dict[str, str] = {}

    # Run all 12 signs concurrently via anyio task group
    async def fetch(sign: str) -> None:
        sign_blurbs[sign] = await _get_sign_blurb(sign, today)

    async with anyio.create_task_group() as tg:
        for sign in ZODIAC_SIGNS:
            tg.start_soon(fetch, sign)

    # Return signs in canonical zodiac order
    ordered = {sign: sign_blurbs[sign] for sign in ZODIAC_SIGNS}

    return {
        "date": today,
        "generated_at": generated_at,
        "signs": ordered,
    }


if __name__ == "__main__":
    import json

    content = anyio.run(generate_daily_content)
    print(json.dumps(content, indent=2))
