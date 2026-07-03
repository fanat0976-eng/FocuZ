"""Tray icon — dynamic icon with timer display."""
import threading
import pystray
from PIL import Image, ImageDraw, ImageFont
from timer import Phase


def create_icon(time_str: str, phase: Phase):
    """Create tray icon with time display."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background color by phase
    colors = {
        Phase.WORK: (50, 180, 80),
        Phase.REST: (80, 130, 220),
        Phase.LONG_REST: (80, 130, 220),
        Phase.PAUSED: (140, 140, 140),
        Phase.IDLE: (100, 100, 100),
    }
    color = colors.get(phase, (100, 100, 100))

    # Round rect background
    draw.rounded_rectangle([2, 2, 62, 62], radius=12, fill=color)

    # Time text
    text = time_str.replace(":", "\n") if len(time_str) <= 5 else time_str
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font = ImageFont.load_default()

    # Split MM and SS for vertical display
    parts = time_str.split(":")
    if len(parts) == 2:
        mm, ss = parts
        bbox_mm = draw.textbbox((0, 0), mm, font=font)
        bbox_ss = draw.textbbox((0, 0), ss, font=font)
        mm_w = bbox_mm[2] - bbox_mm[0]
        mm_h = bbox_mm[3] - bbox_mm[1]
        ss_w = bbox_ss[2] - bbox_ss[0]
        ss_h = bbox_ss[3] - bbox_ss[1]

        total_h = mm_h + ss_h + 2
        y_start = (64 - total_h) // 2

        draw.text(((64 - mm_w) // 2, y_start), mm, fill="white", font=font)
        draw.text(((64 - ss_w) // 2, y_start + mm_h + 2), ss, fill="white", font=font)
    else:
        bbox = draw.textbbox((0, 0), time_str, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((64 - tw) // 2, (64 - th) // 2), time_str, fill="white", font=font)

    return img
