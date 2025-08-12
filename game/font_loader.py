import os
import pygame

# Common Chinese font names to try (macOS, Windows, Linux)
_FONT_CANDIDATES = [
    "PingFang SC",  # macOS
    "Hiragino Sans GB",  # macOS older
    "Heiti SC",
    "Songti SC",
    "STHeiti",
    "STSong",
    "SimHei",  # Windows
    "SimSun",
    "Microsoft YaHei",
    "Noto Sans CJK SC",  # Google Noto
    "WenQuanYi Micro Hei",
]

def load_chinese_font(size: int) -> pygame.font.Font:
    """Try to load a system Chinese font; fallback to default if none found."""
    for name in _FONT_CANDIDATES:
        try:
            return pygame.font.SysFont(name, size)
        except Exception:
            continue
    # Fallback default (may not render Chinese, but prevents crash)
    return pygame.font.Font(None, size)
