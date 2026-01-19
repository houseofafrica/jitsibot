"""
Google Gemini LLM Service for Pipecat
Ultra-fast LLM using Gemini 2.0 Flash
"""
from loguru import logger
from pipecat.services.google import GoogleLLMService


class GeminiLLMService(GoogleLLMService):
    """
    Gemini LLM Service
    Extends Pipecat's Google LLM with custom system prompt injection
    """

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.0-flash-exp",
        system_prompt: str = "",
        temperature: float = 0.7
    ):
        """
        Initialize Gemini LLM service

        Args:
            api_key: Google AI API key
            model: Gemini model to use
            system_prompt: System instructions for the bot
            temperature: Sampling temperature (0-1)
        """
        super().__init__(
            api_key=api_key,
            model=model
        )

        self.system_prompt = system_prompt
        self.temperature = temperature

        logger.info(f"Gemini LLM initialized with model: {model}")
        logger.info(f"System prompt length: {len(system_prompt)} characters")
        logger.info(f"Temperature: {temperature}")

    async def process_frame(self, frame):
        """Process user message and generate response"""
        try:
            # Inject system prompt into the first message
            # This is a simplified approach - in production, use proper context management
            if hasattr(frame, 'text') and frame.text:
                # Prepend system instructions (only needed once, can be optimized)
                full_prompt = f"{self.system_prompt}\n\nUser: {frame.text}\nAssistant:"
                frame.text = full_prompt

            result = await super().process_frame(frame)

            # Log bot response
            if hasattr(result, 'text') and result.text:
                logger.info(f"[BOT] {result.text}")

            return result

        except Exception as e:
            logger.error(f"Gemini LLM error: {e}")
            return frame
