"""
============================================================
Script 1: hello_agent.py
============================================================
Purpose : Prove the Claude Agent SDK is installed and working.
What it does: Sends a simple prompt to Claude using query()
              and prints the response — no tools, no config.
============================================================
"""

import asyncio
from dotenv import load_dotenv

# ── Step 1: Load the API key from .env ──────────────────────
load_dotenv()

# ── Step 2: Import the SDK ──────────────────────────────────
from claude_agent_sdk import query, AssistantMessage, ResultMessage, TextBlock

# ── Step 3: Define the main function ────────────────────────
async def main():
    print("=" * 60)
    print("  StudyBuddy — Hello Agent (SDK Connection Test)")
    print("=" * 60)
    print()

    # query() is the simplest way to talk to Claude via the SDK.
    # It returns an async iterator — we loop through each message.
    async for message in query(prompt="Say hello and introduce yourself in 2 sentences."):

        # AssistantMessage = Claude's thinking / text responses
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

        # ResultMessage = final outcome (success or error)
        elif isinstance(message, ResultMessage):
            print()
            print(f"[Agent finished — status: {message.subtype}]")

    print()
    print("=" * 60)
    print("  SDK is working! You are ready for the next step.")
    print("=" * 60)


# ── Step 4: Run it ──────────────────────────────────────────
if __name__ == "__main__":
    asyncio.run(main())
