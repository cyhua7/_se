from __future__ import annotations

from pathlib import Path
from typing import Optional
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from exporter import to_markdown
from image_module import generate_character_image
from llm_module import generate_character_lore

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="OC Lore Generator MVP")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class GenerateRequest(BaseModel):
    name: str = Field(default="")
    race: str = Field(default="")
    appearance: str = Field(default="")
    personality: str = Field(default="")
    style: str = Field(default="Fantasy")


class ExportRequest(BaseModel):
    name: Optional[str] = ""
    race: Optional[str] = ""
    appearance: Optional[str] = ""
    personality: Optional[str] = ""
    style: Optional[str] = ""
    story: Optional[str] = ""
    image_prompt: Optional[str] = ""
    image_url: Optional[str] = ""
    profile: Optional[dict] = None
    markdown: Optional[str] = None
    source: Optional[str] = None


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html")


@app.post("/api/generate")
def generate(payload: GenerateRequest) -> dict:
    lore = generate_character_lore(
        name=payload.name,
        race=payload.race,
        appearance=payload.appearance,
        personality=payload.personality,
        style=payload.style,
    )
    image_url = generate_character_image(lore["image_prompt"])

    character = {
        "name": lore["profile"]["name"],
        "race": lore["profile"]["race"],
        "appearance": payload.appearance,
        "personality": payload.personality,
        "style": lore["profile"]["style"],
        "profile": lore["profile"],
        "story": lore["story"],
        "image_prompt": lore["image_prompt"],
        "image_url": image_url,
        "source": lore.get("source", "mock"),
    }
    character["markdown"] = to_markdown(character)
    return {"ok": True, "character": character}


@app.post("/api/export")
def export_markdown(payload: ExportRequest) -> Response:
    data = payload.model_dump()
    markdown = data.get("markdown") or to_markdown(data)
    if not markdown.strip():
        raise HTTPException(status_code=400, detail="No content to export")

    filename_base = (
        (data.get("name") or "").strip()
        or ((data.get("profile") or {}).get("name") or "").strip()
        or "character"
    )
    # Keep unicode letters/numbers (including CJK) for the downloaded name, strip only unsafe chars.
    safe = "".join(c for c in filename_base if c.isalnum() or c in ("-", "_", " ")).strip()
    safe = safe.replace(" ", "_") or "character"
    filename_utf8 = f"{safe}.md"
    filename_ascii = "character.md"
    content_disposition = (
        f"attachment; filename=\"{filename_ascii}\"; filename*=UTF-8''{quote(filename_utf8)}"
    )

    return Response(
        content=markdown,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": content_disposition},
    )
