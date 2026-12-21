"""Generate local example backgrounds for the Pillow image generator."""
from pathlib import Path
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "backgrounds"
OUT.mkdir(parents=True, exist_ok=True)

palettes = [
    ("birthday", (42, 70, 155), (255, 195, 75)),
    ("wedding", (130, 45, 95), (255, 220, 190)),
    ("ramadan", (18, 52, 86), (255, 205, 90)),
    ("newyear", (26, 38, 80), (100, 220, 180)),
]

for name, color1, color2 in palettes:
    image = Image.new("RGB", (1080, 1080), color1)
    draw = ImageDraw.Draw(image)
    for i in range(12):
        x = 70 + i * 90
        y = 100 + (i % 4) * 220
        draw.ellipse((x - 35, y - 35, x + 35, y + 35), fill=color2)
    image.save(OUT / f"{name}.jpg", quality=92)

print(f"Created assets in {OUT}")
