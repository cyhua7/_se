from __future__ import annotations

import json
import os
import random
import re
import time
from typing import Any, Dict

from dotenv import load_dotenv

load_dotenv()

DEFAULT_GEMINI_MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
MAX_RETRIES_PER_MODEL = 2


def _get_model_candidates() -> list[str]:
    configured = os.getenv("GEMINI_MODELS", "").strip()
    if configured:
        models = [m.strip() for m in configured.split(",") if m.strip()]
        if models:
            return models

    primary = os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_GEMINI_MODELS[0]
    models = [primary] + [m for m in DEFAULT_GEMINI_MODELS if m != primary]
    return models


def _is_retryable_error(exc: Exception) -> bool:
    code = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    if code is not None:
        try:
            code_int = int(code)
            if code_int == 429 or code_int >= 500:
                return True
        except (TypeError, ValueError):
            pass

    text = f"{type(exc).__name__}: {exc}".upper()
    retryable_tokens = (
        "429",
        "500",
        "502",
        "503",
        "504",
        "UNAVAILABLE",
        "RESOURCE_EXHAUSTED",
        "RATE_LIMIT",
        "INTERNAL",
        "DEADLINE_EXCEEDED",
    )
    return any(token in text for token in retryable_tokens)


def _clean_text(value: Any, fallback: str) -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return fallback


def _mock_lore(name: str, race: str, appearance: str, personality: str, style: str) -> Dict[str, Any]:
    clean_name = _clean_text(name, "Unnamed Wanderer")
    clean_race = _clean_text(race, "Human")
    clean_appearance = _clean_text(appearance, "No appearance details provided.")
    clean_personality = _clean_text(personality, "No personality details provided.")
    clean_style = _clean_text(style, "Fantasy")

    traits = [t.strip() for t in clean_personality.replace("、", ",").split(",") if t.strip()][:4]
    profile = {
        "name": clean_name,
        "race": clean_race,
        "age": "Unknown",
        "occupation": f"{clean_style} Adventurer",
        "traits": traits or ["curious", "resilient", "observant"],
        "appearance_summary": clean_appearance,
        "style": clean_style,
    }

    story = (
        f"In a {clean_style.lower()} world, {clean_name} is a {clean_race.lower()} known for a distinct presence: "
        f"{clean_appearance} "
        f"Driven by a personality described as {clean_personality}, {clean_name} walks the line between "
        f"personal longing and the demands of a changing world. Rumors follow wherever they go, "
        f"hinting at a hidden past and a choice that could reshape their fate."
    )

    image_prompt = (
        f"original character portrait, {clean_name}, {clean_race}, {clean_appearance}, "
        f"personality vibes: {clean_personality}, {clean_style} style, highly detailed, "
        "cinematic lighting, clean composition, concept art, masterpiece, stable diffusion prompt"
    )

    return {
        "profile": profile,
        "story": story,
        "image_prompt": image_prompt,
        "source": "mock",
    }


def _extract_json(text: str) -> Dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise ValueError("Empty response")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Handle fenced code blocks or extra text around JSON.
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        return json.loads(fence_match.group(1))

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start : end + 1])
    raise ValueError("No JSON object found in response")


def _normalize_result(data: Dict[str, Any], name: str, race: str, appearance: str, personality: str, style: str) -> Dict[str, Any]:
    clean_name = _clean_text(name, "Unnamed Wanderer")
    clean_race = _clean_text(race, "Human")
    clean_appearance = _clean_text(appearance, "No appearance details provided.")
    clean_personality = _clean_text(personality, "No personality details provided.")
    clean_style = _clean_text(style, "Fantasy")

    profile_raw = data.get("profile") if isinstance(data.get("profile"), dict) else {}
    traits_raw = profile_raw.get("traits", [])
    traits: list[str] = []
    if isinstance(traits_raw, list):
        traits = [str(t).strip() for t in traits_raw if str(t).strip()][:6]
    elif isinstance(traits_raw, str):
        traits = [t.strip() for t in traits_raw.replace("、", ",").split(",") if t.strip()][:6]
    if not traits:
        traits = [t.strip() for t in clean_personality.replace("、", ",").split(",") if t.strip()][:4] or ["mysterious"]

    profile = {
        "name": _clean_text(profile_raw.get("name"), clean_name),
        "race": _clean_text(profile_raw.get("race"), clean_race),
        "age": _clean_text(profile_raw.get("age"), "Unknown"),
        "occupation": _clean_text(profile_raw.get("occupation"), f"{clean_style} Character"),
        "traits": traits,
        "appearance_summary": _clean_text(profile_raw.get("appearance_summary"), clean_appearance),
        "style": _clean_text(profile_raw.get("style"), clean_style),
    }

    story = _clean_text(data.get("story"), "")
    if not story:
        raise ValueError("Missing story")

    image_prompt = _clean_text(data.get("image_prompt"), "")
    if not image_prompt:
        raise ValueError("Missing image_prompt")

    return {
        "profile": profile,
        "story": story,
        "image_prompt": image_prompt,
        "source": "gemini",
    }


def _generate_with_gemini(name: str, race: str, appearance: str, personality: str, style: str, api_key: str) -> Dict[str, Any]:
    from google import genai  # type: ignore

    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a creative character designer. Generate an original character lore pack based on the user input.
Return ONLY valid JSON (no markdown, no commentary) with this exact schema:
{{
  "profile": {{
    "name": "string",
    "race": "string",
    "age": "string",
    "occupation": "string",
    "traits": ["string", "string", "string"],
    "appearance_summary": "string",
    "style": "string"
  }},
  "story": "string (rich backstory, 2-4 paragraphs, vivid but concise)",
  "image_prompt": "string (English visual prompt for Stable Diffusion, single line, include subject, appearance, outfit, mood, style, lighting, composition, quality tags)"
}}

User input:
- Name: {name or "(not specified)"}
- Race: {race or "(not specified)"}
- Appearance: {appearance or "(not specified)"}
- Personality: {personality or "(not specified)"}
- Style preset: {style or "Fantasy"}

Requirements:
- Keep the character consistent with the input.
- If some fields are missing, creatively fill them in.
- Language rule (strict): Except `image_prompt`, ALL other fields MUST be written in Traditional Chinese (Taiwan usage, 台灣常用語). This includes every text value inside `profile` (name, race, age, occupation, traits, appearance_summary, style) and the full `story`. Do NOT use any Simplified Chinese characters at all; only `image_prompt` may be English.
- `image_prompt` must be fully in English and suitable for Stable Diffusion (single line; include subject, appearance, outfit, mood, style, lighting, composition, quality tags).
- "story" should feel like a character setting/lore entry, vivid but concise (2-4 paragraphs).
""".strip()

    # google-genai SDK (new) API
    errors: list[str] = []
    for model in _get_model_candidates():
        for attempt in range(1, MAX_RETRIES_PER_MODEL + 2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                text = getattr(response, "text", None) or ""
                data = _extract_json(text)
                return _normalize_result(data, name, race, appearance, personality, style)
            except Exception as e:
                errors.append(f"[{model} attempt {attempt}/{MAX_RETRIES_PER_MODEL + 1}] {type(e).__name__}: {e}")
                if attempt <= MAX_RETRIES_PER_MODEL and _is_retryable_error(e):
                    time.sleep(random.uniform(1.0, 2.0))
                    continue
                break

    raise RuntimeError("Gemini API failed for all models and retries:\n" + "\n".join(errors))


def generate_character_lore(
    name: str,
    race: str,
    appearance: str,
    personality: str,
    style: str,
) -> Dict[str, Any]:
    """Generate structured character lore.

    Uses Google Gemini API when GEMINI_API_KEY is configured.
    Falls back to deterministic mock data when no key is set or API call fails.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return _mock_lore(name, race, appearance, personality, style)

    try:
        return _generate_with_gemini(name, race, appearance, personality, style, api_key)
    except Exception as e:
        # Fallback to offline mock for MVP robustness.
        print(f"[llm_module] Gemini API call failed, fallback to mock: {e}")
        return _mock_lore(name, race, appearance, personality, style)
