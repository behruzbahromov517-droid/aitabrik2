import asyncio
import logging
import os
from pathlib import Path


class TTSUnavailable(RuntimeError):
    pass


class LocalTTSService:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    async def synthesize(self, text: str, output_path: str) -> str:
        if not self.enabled:
            raise TTSUnavailable("Lokal TTS o‘chirilgan. .env faylida TTS_ENABLED=true qilib sozlang.")
        try:
            import pyttsx3
        except ImportError as exc:
            raise TTSUnavailable("pyttsx3 o‘rnatilmagan. O‘rnatish: pip install pyttsx3") from exc

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        def run() -> None:
            engine = pyttsx3.init()
            engine.setProperty("rate", 150)
            engine.save_to_file(text, output_path)
            engine.runAndWait()

        await asyncio.to_thread(run)
        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            raise TTSUnavailable("Lokal TTS ovoz fayli yaratolmadi. Windowsda SAPI5 yoki mos TTS modelni tekshiring.")
        return output_path
