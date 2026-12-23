"""Pydantic data models and YAML loader for carousel posts."""

from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator

from src import config


class CarouselGenError(Exception):
    """User-facing error raised for invalid input files or configuration."""


HexColor = Annotated[
    str,
    Field(pattern=r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$"),
]


class ThemeConfig(BaseModel):
    """Visual theme configuration for a post or global default."""

    width: int = Field(default=config.WIDTH, ge=400, le=2160)
    height: int = Field(default=config.HEIGHT, ge=400, le=2700)
    bg_color: HexColor = config.BG_COLOR
    surface_color: HexColor = config.SURFACE_COLOR
    title_color: HexColor = config.TITLE_COLOR
    body_color: HexColor = config.BODY_COLOR
    muted_color: HexColor = config.MUTED_COLOR
    accent_color: HexColor = config.ACCENT_COLOR
    padding: int = Field(default=config.PADDING, ge=24, le=200)
    font_family: str = config.FONT_FAMILY
    display_font_family: str = config.DISPLAY_FONT_FAMILY


class Slide(BaseModel):
    """A single slide within an Instagram post/carousel."""

    title: str = Field(..., min_length=1, max_length=200)
    body: str = Field(..., min_length=1, max_length=1000)
    tag: str | None = Field(default=None, max_length=40)

    @field_validator("title", "body", "tag", mode="before")
    @classmethod
    def strip_text(cls, value: object) -> object:
        """Trim surrounding whitespace from text fields."""
        if isinstance(value, str):
            return value.strip()
        return value


class Post(BaseModel):
    """An Instagram post consisting of one or more slides."""

    id: str = Field(..., pattern=r"^[a-zA-Z0-9_-]+$", min_length=1, max_length=80)
    handle: str | None = Field(default=None, max_length=50)
    tag: str | None = Field(default=None, max_length=40)
    theme: ThemeConfig = Field(default_factory=ThemeConfig)
    slides: list[Slide] = Field(..., min_length=1, max_length=20)


class PostsFile(BaseModel):
    """Top-level structure of posts.yaml."""

    theme: ThemeConfig = Field(default_factory=ThemeConfig)
    posts: list[Post] = Field(..., min_length=1)


def load_posts_file(path: Path) -> PostsFile:
    """Load and validate a YAML posts file into a PostsFile model.

    Args:
        path: Path to the YAML file.

    Returns:
        Validated PostsFile instance.

    Raises:
        CarouselGenError: If the file is missing, unreadable, invalid YAML,
            or fails schema validation.
    """
    if not path.exists():
        raise CarouselGenError(f"Input file not found: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise CarouselGenError(f"Could not read {path}: {exc}") from exc

    try:
        data = yaml.safe_load(raw_text)
    except yaml.YAMLError as exc:
        raise CarouselGenError(f"Invalid YAML in {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise CarouselGenError(
            f"Expected a YAML mapping at top level in {path}, got {type(data).__name__}."
        )

    # Apply top-level theme defaults to posts that don't specify their own theme
    top_theme = data.get("theme")
    if isinstance(top_theme, dict) and isinstance(data.get("posts"), list):
        for post in data["posts"]:
            if isinstance(post, dict):
                merged_theme = {**top_theme, **(post.get("theme") or {})}
                post["theme"] = merged_theme

    try:
        return PostsFile.model_validate(data)
    except ValidationError as exc:
        errors = "; ".join(
            f"{'.'.join(str(loc) for loc in err['loc'])}: {err['msg']}"
            for err in exc.errors()
        )
        raise CarouselGenError(f"Validation error in {path}: {errors}") from exc
