"""Default configuration constants and project paths for carousel-gen."""

from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
TEMPLATES_DIR: Path = PROJECT_ROOT / "templates"
DEFAULT_INPUT_PATH: Path = PROJECT_ROOT / "posts.yaml"
DEFAULT_OUTPUT_DIR: Path = PROJECT_ROOT / "output"

# Canvas (Instagram 1:1 square; 1080x1350 also supported via config/YAML)
WIDTH: int = 1080
HEIGHT: int = 1080

# Typography (system-installed Inter / Inter Display with clean fallbacks)
FONT_FAMILY: str = "'Inter', 'DejaVu Sans', sans-serif"
DISPLAY_FONT_FAMILY: str = "'Inter Display', 'Inter', 'DejaVu Sans', sans-serif"

# Font size steps (largest -> smallest) for auto-fit
TITLE_FONT_SIZES: tuple[int, ...] = (92, 82, 72, 62, 54, 46, 38, 32)
BODY_FONT_SIZES: tuple[int, ...] = (44, 40, 36, 32, 28, 24)

# Theme (high-contrast dark studio palette)
BG_COLOR: str = "#0f111a"
SURFACE_COLOR: str = "#171a26"
TITLE_COLOR: str = "#ff4d6d"
BODY_COLOR: str = "#f1f5f9"
MUTED_COLOR: str = "#94a3b8"
ACCENT_COLOR: str = "#ff4d6d"
BORDER_COLOR: str = "rgba(255, 255, 255, 0.08)"

# Safe layout padding (px)
PADDING: int = 84
HEADER_HEIGHT: int = 56
FOOTER_HEIGHT: int = 64
