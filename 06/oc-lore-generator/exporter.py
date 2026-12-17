from __future__ import annotations

from typing import Dict, Any


def to_markdown(character: Dict[str, Any]) -> str:
    """Convert character data into a neatly formatted Markdown document."""
    profile = character.get("profile", {})
    traits = profile.get("traits", [])
    traits_text = ", ".join(traits) if isinstance(traits, list) else str(traits)

    lines = [
        f"# {character.get('name', 'Unnamed Character')} - Character Lore",
        "",
        "## Profile",
        f"- **Name:** {profile.get('name', character.get('name', ''))}",
        f"- **Race:** {profile.get('race', character.get('race', ''))}",
        f"- **Age:** {profile.get('age', 'Unknown')}",
        f"- **Occupation:** {profile.get('occupation', '')}",
        f"- **Style:** {profile.get('style', character.get('style', ''))}",
        f"- **Traits:** {traits_text}",
        f"- **Appearance:** {profile.get('appearance_summary', character.get('appearance', ''))}",
        "",
        "## Backstory",
        character.get("story", ""),
        "",
        "## Image Prompt",
        "```text",
        character.get("image_prompt", ""),
        "```",
        "",
        "## Image URL",
        character.get("image_url", ""),
        "",
    ]
    return "\n".join(lines)
