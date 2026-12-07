"""
============================================================
Script 2: studybuddy_v1.py
============================================================
Purpose : Build your first agent with BUILT-IN TOOLS.
Tools   : Read (read files), Write (create files),
          WebSearch (search the web)
What it does:
  1. Reads notes.txt
  2. Summarizes the content
  3. Saves the summary to summary.md
============================================================
"""

import asyncio
from dotenv import load_dotenv

# ── Step 1: Load the API key from .env ──────────────────────
load_dotenv()

# ── Step 2: Import the SDK ──────────────────────────────────
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,     # Configure the agent's behavior
    AssistantMessage,       # Claude's text responses
    ResultMessage,          # Final outcome message
    TextBlock,              # A block of text in a message
    ToolUseBlock,           # When Claude calls a tool
    ToolResultBlock,        # The result returned by a tool
)

# ── Step 3: Configure the agent ─────────────────────────────
options = ClaudeAgentOptions(

    # allowed_tools: Which built-in tools Claude can use.
    # These are PRE-APPROVED — Claude won't ask for permission.
    # Full list: Read, Write, Edit, Bash, Glob, Grep, WebSearch, WebFetch
    allowed_tools=["Read", "Write", "WebSearch"],

    # permission_mode: How to handle tools NOT in allowed_tools.
    # "acceptEdits" = auto-approve file edits (Write, Edit).
    # Other options: "default", "plan", "bypassPermissions", "dontAsk"
    permission_mode="acceptEdits",
)

# ── Step 4: Define the prompt ───────────────────────────────
PROMPT = """
Read the file "notes.txt" in the current directory.
Then do the following:
1. Write a clear, beginner-friendly summary (max 200 words).
2. List the 5 most important concepts as bullet points.
3. Save everything to a new file called "summary.md".
"""

# ── Step 5: Run the agent ──────────────────────────────────
async def main():
    print("=" * 60)
    print("  StudyBuddy v1 — Agent with Built-in Tools")
    print("=" * 60)
    print()

    async for message in query(prompt=PROMPT, options=options):

        # ---- Claude's text reasoning ----
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
                elif isinstance(block, ToolUseBlock):
                    # Show which tool Claude is calling
                    print(f"\n  [TOOL CALL] {block.name}")
                    print(f"  [INPUT]     {block.input}")
                    print()

        # ---- Final result ----
        elif isinstance(message, ResultMessage):
            print()
            if message.subtype == "success":
                print("[Agent completed successfully!]")
                print("[Check your folder — summary.md should be there.]")
            else:
                print(f"[Agent finished with status: {message.subtype}]")

    print()
    print("=" * 60)


# ── Step 6: Run it ──────────────────────────────────────────
if __name__ == "__main__":
    asyncio.run(main())
