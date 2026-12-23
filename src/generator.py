"""Orchestrates loading posts from YAML and rendering carousel PNGs."""

from pathlib import Path

from src import config
from src.renderer import (
    RenderedSlideResult,
    fit_and_screenshot_slide,
    open_render_page,
)
from src.schema import CarouselGenError, Post, load_posts_file


def generate_all(
    input_path: Path = config.DEFAULT_INPUT_PATH,
    output_dir: Path = config.DEFAULT_OUTPUT_DIR,
    post_id: str | None = None,
) -> list[RenderedSlideResult]:
    """
    Generate PNG slides for all (or one selected) posts in a YAML file.

    Args:
        input_path: Path to the posts YAML file.
        output_dir: Directory where rendered PNG files will be saved.
        post_id: Optional post ID to filter rendering to a single post.

    Returns:
        List of RenderedSlideResult objects for all generated slides.

    Raises:
        CarouselGenError: If input validation fails or post_id is not found.
    """
    posts_file = load_posts_file(input_path)
    posts: list[Post] = posts_file.posts

    if post_id is not None:
        posts = [p for p in posts if p.id == post_id]
        if not posts:
            raise CarouselGenError(f"Post '{post_id}' not found in {input_path}.")

    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[RenderedSlideResult] = []

    first_theme = posts[0].theme
    with open_render_page(first_theme.width, first_theme.height) as page:
        for post in posts:
            total = len(post.slides)
            for idx, slide in enumerate(post.slides, start=1):
                out_path = output_dir / f"{post.id}_slide{idx}.png"
                result = fit_and_screenshot_slide(
                    page=page,
                    slide=slide,
                    slide_no=idx,
                    total=total,
                    theme=post.theme,
                    out_path=out_path,
                    handle=post.handle,
                    post_tag=post.tag,
                )
                results.append(result)
                print(
                    f"[{post.id}] slide {idx}/{total} -> {result.out_path} "
                    f"(title={result.title_size}px, body={result.body_size}px)"
                )

    return results
