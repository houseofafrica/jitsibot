"""
ElevenLabs TTS Service for Pipecat
High-quality Text-to-Speech with voice cloning
"""
from loguru import logger
from pipecat.services.elevenlabs import ElevenLabsTTSService as PipecatElevenLabs


class ElevenLabsTTSService(PipecatElevenLabs):
    """
    ElevenLabs TTS Service
    Extends Pipecat's native ElevenLabs TTS
    """

    def __init__(
        self,
        api_key: str,
        voice_id: str = "21m00Tcm4TlvDq8ikWAM",  # Default: Rachel voice
        model: str = "eleven_multilingual_v2",
        language: str = "fr-FR"
    ):
        """
        Initialize ElevenLabs TTS service

        Args:
            api_key: ElevenLabs API key
            voice_id: ElevenLabs voice ID
            model: TTS model to use
            language: Language code (e.g., 'fr-FR', 'en-US')
        """
        super().__init__(
            api_key=api_key,
            voice_id=voice_id,
            model=model
        )

        self.language = language

        logger.info(f"ElevenLabs TTS initialized")
        logger.info(f"Voice ID: {voice_id}")
        logger.info(f"Model: {model}")
        logger.info(f"Language: {language}")

    async def process_frame(self, frame):
        """Convert text to speech"""
        try:
            result = await super().process_frame(frame)

            # Log TTS generation
            if hasattr(frame, 'text') and frame.text:
                logger.debug(f"TTS generating audio for: {frame.text[:50]}...")

            return result

        except Exception as e:
            logger.error(f"ElevenLabs TTS error: {e}")
            return frame
