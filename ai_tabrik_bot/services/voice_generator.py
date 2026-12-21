from services.tts_service import LocalTTSService


class VoiceGenerator:
    def __init__(self, enabled: bool = True):
        self.tts = LocalTTSService(enabled)

    async def create(self, text: str, output_path: str) -> str:
        return await self.tts.synthesize(text, output_path)
