#!/usr/bin/env python3
"""Cosmic Agent — Interactive Demo

Run:
    python demo.py

Or with a one-shot question:
    python demo.py "What's my horoscope? I'm a Gemini."
"""

import anyio
import os
import sys
from dotenv import load_dotenv

from claude_agent_sdk import (
    ClaudeSDKClient,
    AssistantMessage,
    TextBlock,
    ResultMessage,
    SystemMessage,
    CLINotFoundError,
    CLIConnectionError,
)
from cosmic_agent.agent import create_agent_options

load_dotenv()

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║                ✨  C O S M I C   A G E N T  ✨              ║
║          AI-Powered Astrology & Wellness Advisor             ║
║                                                              ║
║  Ask about horoscopes, tarot, crystals, numerology,         ║
║  moon phases, retrograde periods, birth charts & more.      ║
║                                                              ║
║  Type 'exit' or press Ctrl+C to end the session.            ║
╚══════════════════════════════════════════════════════════════╝
"""

SAMPLE_PROMPTS = [
    "What's my horoscope today? I'm a Gemini.",
    "Is Mercury in retrograde right now?",
    "What's the current moon phase?",
    "Pull me a tarot card.",
    "What crystals should I carry as a Pisces?",
    "Are Aries and Scorpio compatible?",
    "What's my life path number? My birthday is June 21, 1990.",
    "Tell me about heart chakra healing practices.",
    "Do a three-card tarot reading for my career.",
]


def check_env() -> bool:
    """Verify required environment variables are set."""
    ok = True
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY is not set.")
        print("       Copy .env.example to .env and add your key.")
        ok = False
    if not os.environ.get("STAR_WITNESS_API_KEY"):
        print("INFO:  STAR_WITNESS_API_KEY not set — using demo key (rate-limited).")
        os.environ["STAR_WITNESS_API_KEY"] = "sw_pro_demo_key_789"
    return ok


async def run_interactive() -> None:
    """Interactive multi-turn chat loop."""
    print(BANNER)
    print("Sample questions to try:")
    for i, prompt in enumerate(SAMPLE_PROMPTS[:5], 1):
        print(f"  {i}. {prompt}")
    print()

    options = create_agent_options()

    try:
        async with ClaudeSDKClient(options=options) as client:
            print("🌙 Celeste: Welcome! I'm Celeste, your cosmic guide. The stars are "
                  "aligned and ready to speak — what would you like to explore today?\n")

            while True:
                try:
                    user_input = input("You: ").strip()
                except (KeyboardInterrupt, EOFError):
                    print("\n\n✨ The stars wish you well on your journey. Farewell!\n")
                    break

                if not user_input:
                    continue

                if user_input.lower() in {"exit", "quit", "bye", "farewell", "q"}:
                    print("\n✨ The stars wish you well on your journey. Farewell!\n")
                    break

                print("\n🌙 Celeste: ", end="", flush=True)

                await client.query(user_input)

                async for message in client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for block in message.content:
                            if isinstance(block, TextBlock):
                                print(block.text, end="", flush=True)

                print("\n")

    except CLINotFoundError:
        print("\nERROR: Claude Code CLI not found.")
        print("       Install it with: pip install claude-agent-sdk")
        sys.exit(1)
    except CLIConnectionError as e:
        print(f"\nERROR: Connection error: {e}")
        sys.exit(1)


async def run_oneshot(question: str) -> None:
    """Answer a single question and exit."""
    options = create_agent_options()

    try:
        async with ClaudeSDKClient(options=options) as client:
            await client.query(question)
            async for message in client.receive_response():
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            print(block.text, end="", flush=True)
            print()
    except CLINotFoundError:
        print("ERROR: Claude Code CLI not found. Install with: pip install claude-agent-sdk")
        sys.exit(1)
    except CLIConnectionError as e:
        print(f"ERROR: Connection error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    if not check_env():
        sys.exit(1)

    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        anyio.run(run_oneshot, question)
    else:
        anyio.run(run_interactive)
