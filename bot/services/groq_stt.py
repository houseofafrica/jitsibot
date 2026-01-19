"""
Groq Whisper STT Service for Pipecat
Speech-to-Text using Groq's ultra-fast Whisper API
"""
from loguru import logger
from pipecat.services.groq import GroqSTTService as PipecatGroqSTT


class GroqSTTService(PipecatGroqSTT):
    """
    Groq Whisper STT Service
    Extends Pipecat's native Groq STT with custom logging
    """

    def __init__(
        self,
        api_key: str,
        model: str = "whisper-large-v3",
        language: str = "fr"
    ):
        """
        Initialize Groq STT service

        Args:
            api_key: Groq API key
            model: Whisper model to use
            language: Language code (e.g., 'fr', 'en')
        """
        # Extract language code (fr-FR → fr)
        lang_code = language.split("-")[0] if "-" in language else language

        super().__init__(
            api_key=api_key,
            model=model,
            language=lang_code
        )

        logger.info(f"Groq STT initialized with model: {model}, language: {lang_code}")

    async def process_frame(self, frame):
        """Process audio frame and return transcription"""
        try:
            result = await super().process_frame(frame)

            # Log transcription
            if hasattr(result, 'text') and result.text:
                logger.info(f"[USER] {result.text}")

            return result

        except Exception as e:
            logger.error(f"Groq STT error: {e}")
            return frame
