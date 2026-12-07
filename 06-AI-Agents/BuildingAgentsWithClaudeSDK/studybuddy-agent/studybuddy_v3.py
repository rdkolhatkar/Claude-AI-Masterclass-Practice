"""
============================================================
Script 4: studybuddy_v3.py
============================================================
Purpose : Add an AGENT SKILL to your agent.
New     : setting_sources, "Skill" in allowed_tools,
          .claude/skills/ folder with SKILL.md
What it does:
  1. Loads the study-summary Skill from the project folder
  2. Claude auto-discovers and invokes the Skill
  3. Reads notes.txt and produces a structured summary
     following the Skill's instructions
============================================================
"""

import asyncio
from dotenv import load_dotenv

# ── Step 1: Load the API key from .env ──────────────────────
load_dotenv()

# ── Step 2: Import the SDK ──────────────────────────────────
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AssistantMessage,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
)

# ── Step 3: Configure the agent with Skills ─────────────────
options = ClaudeAgentOptions(

    # setting_sources: Where to load settings from.
    # "project" = loads from .claude/ folder in the current directory.
    # This is REQUIRED to enable Skills.
    # Options: "user" (global), "project" (local), or both.
    setting_sources=["project"],

    # Add "Skill" to allowed_tools so Claude can invoke Skills.
    # Without this, Skills are loaded but Claude can't use them.
    allowed_tools=[
        "Read",         # Built-in: read files
        "Write",        # Built-in: write files
        "Skill",        # Enable Agent Skills
    ],

    permission_mode="acceptEdits",
)

# ── Step 4: Define the prompt ───────────────────────────────
# Notice: we don't tell Claude which Skill to use.
# Claude auto-discovers available Skills and picks the right
# one based on the Skill's description in SKILL.md.
PROMPT = """
Read the file "notes.txt" in the current directory
and create a structured study summary from it.
Save the output to "study_output.md".
"""

# ── Step 5: Run the agent ──────────────────────────────────
async def main():
    print("=" * 60)
    print("  StudyBuddy v3 — Agent with Skills")
    print("=" * 60)
    print()
    print("  [Skill loaded from: .claude/skills/study-summary/SKILL.md]")
    print()

    async for message in query(prompt=PROMPT, options=options):

        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)
                elif isinstance(block, ToolUseBlock):
                    print(f"\n  [TOOL CALL] {block.name}")
                    if block.name == "Skill":
                        print("  [Claude is using an Agent Skill!]")
                    print()

        elif isinstance(message, ResultMessage):
            print()
            if message.subtype == "success":
                print("[Agent completed successfully!]")
                print("[Check your folder — study_output.md should be there.]")
            else:
                print(f"[Agent finished with status: {message.subtype}]")

    print()
    print("=" * 60)


# ── Step 6: Run it ──────────────────────────────────────────
if __name__ == "__main__":
    asyncio.run(main())
