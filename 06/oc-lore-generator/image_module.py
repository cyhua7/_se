from __future__ import annotations

import random
from urllib.parse import quote


def generate_character_image(prompt: str, seed: int | None = None) -> str:
    """Generate an image URL for the character via Pollinations.ai.

    The prompt is URL-encoded and a random seed is attached so each redraw can vary.
    """
    clean_prompt = (prompt or "").strip() or "original character portrait, fantasy style, detailed concept art"
    encoded_prompt = quote(clean_prompt, safe="")
    if seed is None:
        seed = random.randint(0, 2_147_483_647)
    return (
        f"https://image.pollinations.ai/prompt/{encoded_prompt}"
        f"?width=512&height=768&nologo=true&seed={seed}"
    )
