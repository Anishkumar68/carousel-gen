"""Jinja2 HTML templating and Playwright screenshot renderer."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import Page, sync_playwright

from src import config
from src.fit import content_fits
from src.schema import Slide, ThemeConfig


@dataclass(frozen=True)
class RenderedSlideResult:
    """Metadata returned after rendering a single slide image."""

    out_path: Path
    title_size: int
    body_size: int


@lru_cache(maxsize=1)
def get_jinja_env(templates_dir: Path = config.TEMPLATES_DIR) -> Environment:
    """Create a cached Jinja2 environment with HTML autoescaping enabled."""
    return Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def render_slide_html(
    slide: Slide,
    slide_no: int,
    total: int,
    theme: ThemeConfig,
    title_size: int,
    body_size: int,
    handle: str | None = None,
    post_tag: str | None = None,
) -> str:
    """Render the slide HTML string using Jinja2."""
    template = get_jinja_env().get_template("slide.html")
    return template.render(
        title=slide.title,
        body=slide.body,
        tag=slide.tag or post_tag,
        handle=handle,
        slide_no=slide_no,
        total=total,
        theme=theme,
        title_size=title_size,
        body_size=body_size,
    )


@contextmanager
def open_render_page(width: int, height: int) -> Iterator[Page]:
    """Launch a single headless Chromium page for batch slide rendering."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(
                viewport={"width": width, "height": height},
                device_scale_factor=1,
            )
            yield page
        finally:
            browser.close()


def _set_font_sizes(page: Page, title_size: int, body_size: int) -> None:
    """Update #title and #body font sizes directly in the DOM."""
    page.evaluate(
        """([ts, bs]) => {
            document.getElementById('title').style.fontSize = ts + 'px';
            document.getElementById('body').style.fontSize = bs + 'px';
        }""",
        [title_size, body_size],
    )


def fit_and_screenshot_slide(
    page: Page,
    slide: Slide,
    slide_no: int,
    total: int,
    theme: ThemeConfig,
    out_path: Path,
    handle: str | None = None,
    post_tag: str | None = None,
) -> RenderedSlideResult:
    """Auto-fit title and body font sizes on an existing Playwright page and save PNG."""
    page.set_viewport_size({"width": theme.width, "height": theme.height})

    min_title = config.TITLE_FONT_SIZES[-1]
    min_body = config.BODY_FONT_SIZES[-1]

    html = render_slide_html(
        slide=slide,
        slide_no=slide_no,
        total=total,
        theme=theme,
        title_size=min_title,
        body_size=min_body,
        handle=handle,
        post_tag=post_tag,
    )
    page.set_content(html, wait_until="load")
    page.evaluate("() => document.fonts.ready")

    # 1. Pick largest title size that fits alongside minimum body size
    chosen_title = min_title
    for size in config.TITLE_FONT_SIZES:
        _set_font_sizes(page, size, min_body)
        if content_fits(page):
            chosen_title = size
            break

    # 2. Pick largest body size that still keeps both title and body inside #content
    chosen_body = min_body
    for size in config.BODY_FONT_SIZES:
        _set_font_sizes(page, chosen_title, size)
        if content_fits(page):
            chosen_body = size
            break

    _set_font_sizes(page, chosen_title, chosen_body)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(out_path))

    return RenderedSlideResult(
        out_path=out_path,
        title_size=chosen_title,
        body_size=chosen_body,
    )
