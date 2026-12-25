"""Генерирует 12 изображений предметов Winter Mystery Collection.

Запуск: python -m scripts.generate_winter_assets
Картинки кладутся в bot/assets/winter/<item_id>.png.
"""

from pathlib import Path

from PIL import Image, ImageDraw

OUT_DIR = Path(__file__).resolve().parent.parent / "bot" / "assets" / "winter"
SIZE = 512

# id, основной цвет, акцент, фон1, фон2
ITEMS: tuple[tuple[str, str, str, str, str], ...] = (
    ("snowflake", "#8fd3ff", "#ffffff", "#0f2a5c", "#1e4d91"),
    ("gift", "#ff5a5a", "#ffd166", "#3a1230", "#7b1f4b"),
    ("tree", "#2ecc71", "#ffe066", "#08281c", "#0f5132"),
    ("star", "#ffd166", "#fff3c4", "#2b1a4d", "#4b2a7a"),
    ("bell", "#f4b942", "#fff1b8", "#3a2a0a", "#7a5a12"),
    ("stocking", "#e63946", "#f1faee", "#2b1220", "#5c1f33"),
    ("candle", "#ffb703", "#fff3b0", "#1c1c2b", "#33334d"),
    ("sweater", "#e76f51", "#f4a261", "#231a14", "#4a3224"),
    ("ornament", "#ff4d6d", "#ffd166", "#1b1035", "#3c1f66"),
    ("mitten", "#4cc9f0", "#f72585", "#0b2036", "#1d4066"),
    ("snowman", "#e9ecef", "#ff8fa3", "#12303a", "#1f5a6b"),
    ("flame", "#ff7b00", "#ffd60a", "#2a0f0f", "#5c1a1a"),
)


def _font(size: int):
    from PIL import ImageFont

    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _gradient(c1: str, c2: str) -> Image.Image:
    base = Image.new("RGB", (SIZE, SIZE), c1)
    draw = ImageDraw.Draw(base)
    r1, g1, b1 = Image.new("RGB", (1, 1), c1).getpixel((0, 0))
    r2, g2, b2 = Image.new("RGB", (1, 1), c2).getpixel((0, 0))
    for y in range(SIZE):
        k = y / (SIZE - 1)
        color = (
            int(r1 + (r2 - r1) * k),
            int(g1 + (g2 - g1) * k),
            int(b1 + (b2 - b1) * k),
        )
        draw.line([(0, y), (SIZE, y)], fill=color)
    return base


def _draw_icon(draw: ImageDraw.ImageDraw, item_id: str, primary: str, accent: str) -> None:
    cx, cy = SIZE // 2, 210
    if item_id == "snowflake":
        for _ in range(0, 180, 60):
            draw.line([(cx - 140, cy), (cx + 140, cy)], fill=accent, width=10)
            draw.line([(cx - 110, cy + 80), (cx + 110, cy - 80)], fill=accent, width=10)
            draw.line([(cx - 110, cy - 80), (cx + 110, cy + 80)], fill=accent, width=10)
    elif item_id == "gift":
        draw.rectangle([cx - 120, cy - 60, cx + 120, cy + 130], fill=primary, outline=accent, width=8)
        draw.rectangle([cx - 20, cy - 60, cx + 20, cy + 130], fill=accent)
        draw.rectangle([cx - 130, cy - 100, cx + 130, cy - 60], fill=primary, outline=accent, width=8)
        draw.ellipse([cx - 60, cy - 150, cx, cy - 90], outline=accent, width=10)
        draw.ellipse([cx, cy - 150, cx + 60, cy - 90], outline=accent, width=10)
    elif item_id == "tree":
        draw.polygon([(cx, cy - 150), (cx - 120, cy + 20), (cx + 120, cy + 20)], fill=primary)
        draw.polygon([(cx, cy - 70), (cx - 150, cy + 130), (cx + 150, cy + 130)], fill=primary)
        draw.rectangle([cx - 25, cy + 130, cx + 25, cy + 180], fill="#8d5524")
        draw.ellipse([cx - 20, cy - 140, cx + 20, cy - 100], fill=accent)
    elif item_id == "star":
        import math

        points = []
        for i in range(10):
            radius = 150 if i % 2 == 0 else 65
            angle = math.pi / 2 + i * math.pi / 5
            points.append((cx + radius * math.cos(angle), cy - radius * math.sin(angle)))
        draw.polygon(points, fill=primary, outline=accent)
    elif item_id == "bell":
        draw.ellipse([cx - 120, cy - 130, cx + 120, cy + 110], fill=primary, outline=accent, width=8)
        draw.rectangle([cx - 120, cy + 20, cx + 120, cy + 80], fill=primary, outline=accent, width=8)
        draw.ellipse([cx - 28, cy + 80, cx + 28, cy + 136], fill=accent)
        draw.ellipse([cx - 90, cy - 90, cx - 60, cy - 60], fill=accent)
    elif item_id == "stocking":
        draw.polygon(
            [(cx - 80, cy - 150), (cx + 60, cy - 150), (cx + 90, cy + 60), (cx + 170, cy + 60),
             (cx + 170, cy + 140), (cx - 80, cy + 140)],
            fill=primary,
        )
        draw.rectangle([cx - 90, cy - 170, cx + 70, cy - 130], fill=accent)
    elif item_id == "candle":
        draw.rectangle([cx - 55, cy - 80, cx + 55, cy + 150], fill=primary)
        draw.polygon([(cx, cy - 190), (cx - 45, cy - 80), (cx + 45, cy - 80)], fill=accent)
        draw.rectangle([cx - 100, cy + 150, cx + 100, cy + 180], fill="#6b4f3a")
    elif item_id == "sweater":
        draw.rectangle([cx - 100, cy - 80, cx + 100, cy + 140], fill=primary)
        draw.rectangle([cx - 170, cy - 80, cx - 100, cy + 40], fill=primary)
        draw.rectangle([cx + 100, cy - 80, cx + 170, cy + 40], fill=primary)
        for y in range(cy - 50, cy + 130, 40):
            draw.line([(cx - 100, y), (cx + 100, y)], fill=accent, width=10)
    elif item_id == "ornament":
        draw.ellipse([cx - 130, cy - 130, cx + 130, cy + 130], fill=primary, outline=accent, width=10)
        draw.rectangle([cx - 45, cy - 170, cx + 45, cy - 120], fill=accent)
        draw.ellipse([cx - 90, cy - 90, cx - 40, cy - 40], fill=accent)
    elif item_id == "mitten":
        draw.ellipse([cx - 110, cy - 110, cx + 80, cy + 110], fill=primary)
        draw.rectangle([cx + 50, cy - 60, cx + 110, cy + 20], fill=primary)
        draw.rectangle([cx - 130, cy + 100, cx + 90, cy + 150], fill=accent)
    elif item_id == "snowman":
        draw.ellipse([cx - 140, cy + 10, cx + 140, cy + 180], fill="#f8f9fa")
        draw.ellipse([cx - 95, cy - 90, cx + 95, cy + 90], fill="#f8f9fa")
        draw.ellipse([cx - 40, cy - 40, cx - 18, cy - 18], fill="#222222")
        draw.ellipse([cx + 18, cy - 40, cx + 40, cy - 18], fill="#222222")
        draw.polygon([(cx, cy - 5), (cx + 55, cy + 10), (cx, cy + 20)], fill="#ff8c42")
        draw.rectangle([cx - 90, cy - 120, cx + 90, cy - 85], fill=primary)
    elif item_id == "flame":
        draw.ellipse([cx - 130, cy - 50, cx + 130, cy + 180], fill=primary)
        draw.polygon([(cx, cy - 190), (cx - 70, cy - 10), (cx + 70, cy - 10)], fill=accent)
        draw.ellipse([cx - 55, cy + 20, cx + 55, cy + 130], fill="#fff3b0")


def render_item(item_id: str, primary: str, accent: str, bg1: str, bg2: str) -> Path:
    image = _gradient(bg1, bg2)
    draw = ImageDraw.Draw(image)
    # Снежинки на фоне
    for i in range(14):
        x = (i * 97 + 37) % SIZE
        y = (i * 53 + 71) % SIZE
        r = 4 + (i % 3) * 2
        draw.ellipse([x, y, x + r, y + r], fill="#ffffff")
    _draw_icon(draw, item_id, primary, accent)
    font = _font(30)
    draw.text((SIZE // 2, 440), item_id.upper(), fill="#ffffff", font=font, anchor="mm")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{item_id}.png"
    image.save(path, "PNG")
    return path


def main() -> None:
    for item in ITEMS:
        print(render_item(*item))


if __name__ == "__main__":
    main()
