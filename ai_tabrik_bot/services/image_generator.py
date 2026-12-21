import asyncio
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter


SIZES = {"telegram": (1080, 1080), "instagram_post": (1080, 1080), "instagram_story": (1080, 1920), "square": (1080, 1080), "vertical": (1080, 1920)}


class ImageGenerator:
    def __init__(self, storage_path: str = "storage"):
        self.storage_path = Path(storage_path)

    @staticmethod
    def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        candidates = [
            "C:/Windows/Fonts/arial.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size=size)
        return ImageFont.load_default()

    @staticmethod
    def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, width: int) -> list[str]:
        words = text.split()
        lines, current = [], ""
        for word in words:
            trial = f"{current} {word}".strip()
            box = draw.textbbox((0, 0), trial, font=font)
            if box[2] - box[0] <= width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    async def create(self, name: str, text: str, format_name: str = "telegram", category: str = "tabrik") -> str:
        return await asyncio.to_thread(self._create, name, text, format_name, category)

    def _create(self, name: str, text: str, format_name: str, category: str) -> str:
        size = SIZES.get(format_name, SIZES["telegram"])
        w, h = size
        from PIL import ImageColor
        bg = Image.new("RGB", size, ImageColor.getrgb("#18265c"))
        glow = Image.new("RGBA", size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse((w * .05, h * .07, w * .95, h * .55), fill=(255, 180, 70, 95))
        glow = glow.filter(ImageFilter.GaussianBlur(w // 18))
        bg = Image.alpha_composite(bg.convert("RGBA"), glow)
        draw = ImageDraw.Draw(bg)

        title_font = self._font(max(38, w // 18), True)
        name_font = self._font(max(48, w // 13), True)
        body_font = self._font(max(30, w // 24), False)

        title = category.upper()
        tb = draw.textbbox((0, 0), title, font=title_font)
        draw.text(((w - (tb[2]-tb[0])) / 2, h * .08), title, fill=(255, 210, 90, 255), font=title_font)
        nb = draw.textbbox((0, 0), name, font=name_font)
        draw.text(((w - (nb[2]-nb[0])) / 2, h * .17), name, fill="white", font=name_font)

        lines = self._wrap(draw, text, body_font, int(w * .76))
        line_height = body_font.size + 14
        total = len(lines) * line_height
        y = max(int(h * .30), int((h - total) / 2))
        for line in lines:
            lb = draw.textbbox((0, 0), line, font=body_font)
            draw.text(((w - (lb[2]-lb[0])) / 2, y), line, fill="white", font=body_font)
            y += line_height

        draw.rounded_rectangle((w*.08, h*.86, w*.92, h*.93), radius=30, fill=(255,255,255,30), outline=(255,255,255,80), width=3)
        footer = "AI TABRIK BOT"
        fb = draw.textbbox((0, 0), footer, font=title_font)
        draw.text(((w-(fb[2]-fb[0]))/2, h*.875), footer, fill=(255,230,180,255), font=title_font)

        out_dir = self.storage_path / "images"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"tabrik_{category}_{w}x{h}_{os.getpid()}_{abs(hash(text)) % 100000}.png"
        bg.convert("RGB").save(out, "PNG", quality=95)
        return str(out)
