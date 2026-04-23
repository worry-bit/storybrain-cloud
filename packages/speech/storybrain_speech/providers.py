from abc import ABC, abstractmethod
from hashlib import sha256

from storybrain_shared.schemas import TTSResult


class TTSProvider(ABC):
    @abstractmethod
    def synthesize(self, text: str, voice_profile: str) -> TTSResult:
        raise NotImplementedError


class MockTTSProvider(TTSProvider):
    provider_name = "mock-tts"

    def synthesize(self, text: str, voice_profile: str) -> TTSResult:
        digest = sha256(f"{voice_profile}:{text}".encode("utf-8")).hexdigest()[:16]
        estimated_duration = max(3, min(60, len(text) // 8))
        return TTSResult(
            provider=self.provider_name,
            audio_url=f"mock://tts/{digest}.mp3",
            voice_profile=voice_profile,
            duration_seconds=estimated_duration,
            text_preview=text[:120],
        )
