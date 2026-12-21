import asyncio
import os
import shutil
from pathlib import Path


class VideoGenerator:
    def __init__(self, storage_path: str = "storage"):
        self.storage_path = Path(storage_path)

    async def create(self, name: str, text: str, resolution: str = "720p", vertical: bool = True,
                     audio_path: str | None = None) -> str:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("FFmpeg topilmadi. Windowsda ffmpeg.exe'ni o'rnating va PATH ga qo'shing.")

        from services.image_generator import ImageGenerator
        image = await ImageGenerator(str(self.storage_path)).create(name, text, "instagram_story" if vertical else "instagram_post", "tabrik")
        out_dir = self.storage_path / "videos"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"tabrik_{abs(hash(text + name)) % 1000000}.mp4"
        size = "720:1280" if vertical else "1280:720"
        command = [ffmpeg, "-y", "-loop", "1", "-i", image, "-vf",
                   "fade=t=in:st=0:d=1,fade=t=out:st=8:d=1,scale=" + size,
                   "-t", "9", "-r", "30", "-pix_fmt", "yuv420p", "-an", str(out)]
        if audio_path and os.path.exists(audio_path):
            command = [ffmpeg, "-y", "-loop", "1", "-i", image, "-i", audio_path,
                       "-vf", "fade=t=in:st=0:d=1,fade=t=out:st=8:d=1,scale=" + size,
                       "-t", "9", "-r", "30", "-pix_fmt", "yuv420p", "-shortest", str(out)]

        def run() -> None:
            import subprocess
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                raise RuntimeError(result.stderr[-1000:] or "FFmpeg video yaratishda xato berdi.")

        await asyncio.to_thread(run)
        return str(out)
