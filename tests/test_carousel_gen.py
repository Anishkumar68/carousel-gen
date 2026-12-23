"""Tests for schema validation, HTML templating, auto-fit, and PNG rendering."""

from pathlib import Path
import struct

import pytest

from src import config
from src.generator import generate_all
from src.renderer import render_slide_html
from src.schema import CarouselGenError, Slide, ThemeConfig, load_posts_file


def _read_png_dimensions(path: Path) -> tuple[int, int]:
    """Read (width, height) from a PNG file header without extra dependencies."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "Not a valid PNG file"
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def test_load_posts_file_valid(tmp_path: Path) -> None:
    yaml_path = tmp_path / "posts.yaml"
    yaml_path.write_text(
        """
theme:
  bg_color: "#111111"
posts:
  - id: demo_post
    tag: "Tips"
    handle: "@demo"
    slides:
      - title: "  Hello World  "
        body: "Body text"
""",
        encoding="utf-8",
    )
    parsed = load_posts_file(yaml_path)
    assert len(parsed.posts) == 1
    post = parsed.posts[0]
    assert post.id == "demo_post"
    assert post.theme.bg_color == "#111111"
    assert post.slides[0].title == "Hello World"


def test_load_posts_file_missing(tmp_path: Path) -> None:
    with pytest.raises(CarouselGenError, match="not found"):
        load_posts_file(tmp_path / "missing.yaml")


def test_load_posts_file_invalid_color(tmp_path: Path) -> None:
    yaml_path = tmp_path / "bad.yaml"
    yaml_path.write_text(
        """
posts:
  - id: bad_color
    theme:
      bg_color: "not-a-hex"
    slides:
      - title: "Hi"
        body: "There"
""",
        encoding="utf-8",
    )
    with pytest.raises(CarouselGenError, match="Validation error"):
        load_posts_file(yaml_path)


def test_render_slide_html_escapes_user_content() -> None:
    html = render_slide_html(
        slide=Slide(title="<script>alert(1)</script>", body="A & B"),
        slide_no=2,
        total=4,
        theme=ThemeConfig(),
        title_size=72,
        body_size=36,
        handle="@dev",
        post_tag="Python",
    )
    assert "<script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "A &amp; B" in html
    assert "02 / 04" in html
    assert "@dev" in html
    assert "Python" in html


def test_generate_all_renders_pngs_and_autofits(tmp_path: Path) -> None:
    yaml_path = tmp_path / "posts.yaml"
    yaml_path.write_text(
        """
posts:
  - id: fit_test
    tag: "Auto Fit"
    handle: "@carousel.gen"
    slides:
      - title: "Short Title"
        body: "Short body."
      - title: "A Much Longer Title That Should Scale Down Cleanly Without Overflowing"
        body: "This is a deliberately long paragraph of body text designed to verify that the auto-fit loop shrinks the font size so that everything stays comfortably inside the safe content area without colliding with the header or footer."
""",
        encoding="utf-8",
    )
    out_dir = tmp_path / "out"
    results = generate_all(input_path=yaml_path, output_dir=out_dir)

    assert len(results) == 2
    for res in results:
        assert res.out_path.exists()
        assert _read_png_dimensions(res.out_path) == (config.WIDTH, config.HEIGHT)

    short_res, long_res = results
    assert long_res.title_size <= short_res.title_size
    assert long_res.body_size <= short_res.body_size
