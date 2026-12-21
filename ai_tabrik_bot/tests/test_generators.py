import os
import shutil
import pytest

from services.greeting_generator import GreetingGenerator
from services.image_generator import ImageGenerator


@pytest.mark.asyncio
async def test_greeting_fallback():
    class FakeSession:
        pass
    text = await GreetingGenerator().generate(FakeSession(), "birthday", "Ali", "do‘st", "samimiy", "short")
    assert "Ali" in text


@pytest.mark.asyncio
async def test_image_generation(tmp_path):
    output = await ImageGenerator(str(tmp_path)).create("Ali", "Ali, tug‘ilgan kuningiz muborak bo‘lsin!", "square", "Tug‘ilgan kun")
    assert os.path.exists(output)
    assert os.path.getsize(output) > 1000


@pytest.mark.asyncio
async def test_video_requires_ffmpeg(tmp_path):
    from services.video_generator import VideoGenerator
    if not shutil.which("ffmpeg"):
        with pytest.raises(RuntimeError, match="FFmpeg"):
            await VideoGenerator(str(tmp_path)).create("Ali", "Tabrik")
