"""
============================================================
Script 3: studybuddy_v2.py
============================================================
Purpose : Add a CUSTOM MCP TOOL to your agent.
New     : @tool decorator, create_sdk_mcp_server,
          ClaudeSDKClient (replaces query() for custom tools)
What it does:
  1. Defines a custom "flashcard_creator" tool
  2. Wraps it in an in-process MCP server
  3. Claude reads notes.txt and calls our custom tool
     to generate flashcards
============================================================
"""

import asyncio
import json
from dotenv import load_dotenv

# ── Step 1: Load the API key from .env ──────────────────────
load_dotenv()

# ── Step 2: Import the SDK ──────────────────────────────────
from claude_agent_sdk import (
    tool,                    # Decorator to define custom tools
    create_sdk_mcp_server,   # Create an in-process MCP server
    ClaudeAgentOptions,      # Configure the agent
    ClaudeSDKClient,         # Interactive client (needed for custom tools)
    AssistantMessage,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
)

# ── Step 3: Define a custom tool ────────────────────────────
# The @tool decorator takes three arguments:
#   1. Tool name   — how Claude sees it
#   2. Description — helps Claude decide WHEN to use it
#   3. Input schema — what parameters the tool accepts

@tool(
    "flashcard_creator",
    "Create study flashcards from a topic. Takes a topic string and a list of "
    "question-answer pairs. Returns formatted flashcards as text.",
    {
        "topic": str,           # The subject of the flashcards
        "cards": list,          # List of {"question": "...", "answer": "..."} dicts
    }
)
async def flashcard_creator(args):
    """
    This function runs locally in YOUR Python process.
    Claude calls it via MCP — no external server needed.
    """
    topic = args["topic"]
    cards = args["cards"]

    # Build formatted flashcard output
    output_lines = []
    output_lines.append(f"FLASHCARDS: {topic}")
    output_lines.append("=" * 50)

    for i, card in enumerate(cards, 1):
        question = card.get("question", "No question provided")
        answer = card.get("answer", "No answer provided")
        output_lines.append(f"\n  Card {i}:")
        output_lines.append(f"  Q: {question}")
        output_lines.append(f"  A: {answer}")
        output_lines.append("-" * 50)

    output_lines.append(f"\nTotal: {len(cards)} flashcard(s) created.")
    result_text = "\n".join(output_lines)

    # Print to terminal so students can see the flashcards live
    print("\n" + result_text + "\n")

    # Return format required by MCP
    return {
        "content": [
            {"type": "text", "text": result_text}
        ]
    }

# ── Step 4: Create an in-process MCP server ─────────────────
# This wraps our tool into an MCP server that runs INSIDE
# our Python app — no subprocess, no external process.
study_server = create_sdk_mcp_server(
    name="study-tools",
    version="1.0.0",
    tools=[flashcard_creator],      # Add our custom tool
)

# ── Step 5: Configure the agent ─────────────────────────────
options = ClaudeAgentOptions(

    # Register the MCP server — the key "study" becomes part
    # of the tool name: mcp__study__flashcard_creator
    mcp_servers={"study": study_server},

    # Pre-approve BOTH built-in and custom tools
    allowed_tools=[
        "Read",                             # Built-in: read files
        "Write",                            # Built-in: write/save files
        "mcp__study__flashcard_creator",    # Custom: our flashcard tool
    ],

    permission_mode="acceptEdits",
)

# ── Step 6: Define the prompt ───────────────────────────────
PROMPT = """
Read the file "notes.txt" in the current directory.
Then use the flashcard_creator tool to create 5 flashcards
covering the most important concepts from the notes.
Each flashcard should have a clear question and a concise answer.
After creating the flashcards, save the complete output to a
file called "flashcards.md" in the current directory.
"""

# ── Step 7: Run the agent with ClaudeSDKClient ──────────────
# We use ClaudeSDKClient instead of query() because
# custom tools and hooks require the interactive client.

async def main():
    print("=" * 60)
    print("  StudyBuddy v2 — Agent with Custom MCP Tool")
    print("=" * 60)
    print()

    # "async with" ensures proper startup and cleanup
    async with ClaudeSDKClient(options=options) as client:

        # Send the prompt
        await client.query(PROMPT)

        # Stream the response
        async for message in client.receive_response():

            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)
                    elif isinstance(block, ToolUseBlock):
                        print(f"\n  [TOOL CALL] {block.name}")
                        print(f"  [INPUT]     {json.dumps(block.input, indent=2)}")
                        print()

            elif isinstance(message, ResultMessage):
                print()
                if message.subtype == "success":
                    print("[Agent completed successfully!]")
                    print("[Flashcards created and saved to flashcards.md!]")
                else:
                    print(f"[Agent finished with status: {message.subtype}]")

    print()
    print("=" * 60)


# ── Step 8: Run it ──────────────────────────────────────────
if __name__ == "__main__":
    asyncio.run(main())