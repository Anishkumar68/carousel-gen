"""DOM overflow and boundary checks for slide auto-fitting."""

from playwright.sync_api import Page


def content_fits(page: Page) -> bool:
    """Return True when title and body fit inside #content without clipping or overflow.

    Why:
        Checking only the outer y-coordinate misses horizontal word overflow and
        collisions with the header/footer when flex-centered content grows.
        Evaluating scroll dimensions and bounding rects against #content ensures
        both #title and #body stay strictly inside the safe content zone.
    """
    return bool(
        page.evaluate(
            """() => {
                const content = document.getElementById('content');
                const title = document.getElementById('title');
                const body = document.getElementById('body');
                if (!content || !title || !body) return false;

                const cRect = content.getBoundingClientRect();
                const tRect = title.getBoundingClientRect();
                const bRect = body.getBoundingClientRect();

                const tol = 1.5;
                const noScrollOverflow =
                    content.scrollHeight <= content.clientHeight + tol &&
                    content.scrollWidth <= content.clientWidth + tol &&
                    title.scrollWidth <= title.clientWidth + tol &&
                    body.scrollWidth <= body.clientWidth + tol;

                const withinBounds =
                    tRect.top >= cRect.top - tol &&
                    bRect.bottom <= cRect.bottom + tol &&
                    tRect.left >= cRect.left - tol &&
                    tRect.right <= cRect.right + tol &&
                    bRect.left >= cRect.left - tol &&
                    bRect.right <= cRect.right + tol;

                return noScrollOverflow && withinBounds;
            }"""
        )
    )
