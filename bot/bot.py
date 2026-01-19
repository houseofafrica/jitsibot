"""
JitsiBot - Bot Pipecat principal
Charge la persona depuis la DB et rejoint la room Daily.co
"""
import os
import asyncio
import sys
from loguru import logger
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

# Import Pipecat core
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.transports.services.daily import DailyParams, DailyTransport
from pipecat.vad.silero import SileroVADAnalyzer

# Import custom services
from services.groq_stt import GroqSTTService
from services.gemini_llm import GeminiLLMService
from services.elevenlabs_tts import ElevenLabsTTSService

# Configure logging
logger.remove()
logger.add(sys.stdout, level="INFO", format="<green>{time}</green> | <level>{level}</level> | {message}")

# Get environment variables
ROOM_URL = os.getenv("ROOM_URL")
PERSONA_ID = os.getenv("PERSONA_ID")
BOT_ID = os.getenv("BOT_ID")
ROOM_ID = os.getenv("ROOM_ID")
DATABASE_URL = os.getenv("DATABASE_URL")
DAILY_API_KEY = os.getenv("DAILY_API_KEY")

# Validate required environment variables
if not all([ROOM_URL, PERSONA_ID, BOT_ID, ROOM_ID, DATABASE_URL, DAILY_API_KEY]):
    logger.error("Missing required environment variables")
    logger.error(f"ROOM_URL: {ROOM_URL}")
    logger.error(f"PERSONA_ID: {PERSONA_ID}")
    logger.error(f"BOT_ID: {BOT_ID}")
    logger.error(f"ROOM_ID: {ROOM_ID}")
    logger.error(f"DATABASE_URL: {'set' if DATABASE_URL else 'missing'}")
    logger.error(f"DAILY_API_KEY: {'set' if DAILY_API_KEY else 'missing'}")
    sys.exit(1)


async def save_conversation_to_db(speaker_type: str, text: str, speaker_name: str = None):
    """Save conversation message to database"""
    try:
        # Convert async DATABASE_URL to sync for this simple operation
        sync_db_url = DATABASE_URL.replace("+asyncpg", "")
        engine = create_engine(sync_db_url)

        from api.models import Conversation

        with Session(engine) as session:
            conversation = Conversation(
                bot_id=int(BOT_ID),
                room_id=int(ROOM_ID),
                speaker_name=speaker_name,
                speaker_type=speaker_type,
                message_text=text
            )
            session.add(conversation)
            session.commit()
            logger.debug(f"Saved to DB: [{speaker_type}] {text[:50]}...")

    except Exception as e:
        logger.error(f"Failed to save conversation to DB: {e}")


async def main():
    """Main bot function"""
    logger.info("=" * 60)
    logger.info("JitsiBot starting...")
    logger.info(f"Room URL: {ROOM_URL}")
    logger.info(f"Persona ID: {PERSONA_ID}")
    logger.info(f"Bot ID: {BOT_ID}")
    logger.info("=" * 60)

    # 1. Load persona from database
    try:
        sync_db_url = DATABASE_URL.replace("+asyncpg", "")
        engine = create_engine(sync_db_url)

        from api.models import Persona

        with Session(engine) as session:
            persona = session.scalar(select(Persona).where(Persona.id == int(PERSONA_ID)))

        if not persona:
            logger.error(f"Persona {PERSONA_ID} not found in database")
            sys.exit(1)

        logger.info(f"Loaded persona: {persona.name}")
        logger.info(f"System prompt: {persona.system_prompt[:100]}...")
        logger.info(f"Voice ID: {persona.voice_id}")
        logger.info(f"Language: {persona.language}")
        logger.info(f"Temperature: {persona.temperature}")

    except Exception as e:
        logger.error(f"Failed to load persona from database: {e}")
        sys.exit(1)

    # 2. Initialize Daily transport
    try:
        transport = DailyTransport(
            room_url=ROOM_URL,
            token=DAILY_API_KEY,
            bot_name=persona.name,
            params=DailyParams(
                audio_in_enabled=True,
                audio_out_enabled=True,
                video_out_enabled=False,  # Phase 1: Audio only
                vad_enabled=True,
                vad_analyzer=SileroVADAnalyzer(),
                transcription_enabled=False  # We use Groq STT
            )
        )
        logger.info("Daily transport initialized")

    except Exception as e:
        logger.error(f"Failed to initialize Daily transport: {e}")
        sys.exit(1)

    # 3. Initialize services
    try:
        # STT (Groq Whisper)
        stt_service = GroqSTTService(
            api_key=os.getenv("GROQ_API_KEY"),
            model="whisper-large-v3",
            language=persona.language
        )
        logger.info("Groq STT service initialized")

        # LLM (Gemini)
        llm_service = GeminiLLMService(
            api_key=os.getenv("GOOGLE_API_KEY"),
            model="gemini-2.0-flash-exp",
            system_prompt=persona.system_prompt,
            temperature=persona.temperature
        )
        logger.info("Gemini LLM service initialized")

        # TTS (ElevenLabs)
        tts_service = ElevenLabsTTSService(
            api_key=os.getenv("ELEVENLABS_API_KEY"),
            voice_id=persona.voice_id,
            model="eleven_multilingual_v2",
            language=persona.language
        )
        logger.info("ElevenLabs TTS service initialized")

    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        sys.exit(1)

    # 4. Hook services to log conversations
    # Wrap STT to log user messages
    original_stt_process = stt_service.process_frame
    async def stt_with_logging(frame):
        result = await original_stt_process(frame)
        if hasattr(result, 'text') and result.text:
            await save_conversation_to_db('user', result.text)
        return result
    stt_service.process_frame = stt_with_logging

    # Wrap LLM to log bot responses
    original_llm_process = llm_service.process_frame
    async def llm_with_logging(frame):
        result = await original_llm_process(frame)
        if hasattr(result, 'text') and result.text:
            await save_conversation_to_db('bot', result.text)
        return result
    llm_service.process_frame = llm_with_logging

    # 5. Create pipeline
    try:
        pipeline = Pipeline([
            transport.input(),
            stt_service,
            llm_service,
            tts_service,
            transport.output()
        ])

        logger.info("Pipeline created successfully")
        logger.info("Pipeline: Transport → STT → LLM → TTS → Transport")

    except Exception as e:
        logger.error(f"Failed to create pipeline: {e}")
        sys.exit(1)

    # 6. Create pipeline task
    task = PipelineTask(pipeline, PipelineParams(
        allow_interruptions=True,
        enable_metrics=True,
        enable_usage_metrics=True
    ))

    # 7. Run the bot
    try:
        logger.info("=" * 60)
        logger.info(f"Bot '{persona.name}' joining room...")
        logger.info(f"Room URL: {ROOM_URL}")
        logger.info("=" * 60)

        runner = PipelineRunner()
        await runner.run(task)

    except KeyboardInterrupt:
        logger.info("Bot stopped by user (Ctrl+C)")

    except Exception as e:
        logger.error(f"Bot crashed: {e}")
        # Update bot status to error in database
        try:
            from api.models import Bot
            with Session(engine) as session:
                bot = session.get(Bot, int(BOT_ID))
                if bot:
                    bot.status = "error"
                    bot.error_message = str(e)
                    session.commit()
        except:
            pass

    finally:
        logger.info("Bot shutting down...")
        await transport.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
