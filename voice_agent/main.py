
import logging
import uuid

from dotenv import load_dotenv

from livekit import agents
from langchain_core.messages import ToolMessage
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    TurnHandlingOptions,
    inference,
)
from livekit.plugins import langchain as lk_langchain

from config import settings
from langchain_agent import lauki_agent


load_dotenv()


# ---------------------------------------------------------------------------
# Logging Configuration
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Filter Tool Messages
# ---------------------------------------------------------------------------

def _is_tool_token(item: object) -> bool:
    """Identify ToolMessage metadata pairs emitted by the tools node."""
    return (
        isinstance(item, tuple)
        and len(item) == 2
        and isinstance(item[0], ToolMessage)
    )


class SpeechOnlyGraph:
    """Wrap the graph so tool return values never reach TTS."""

    def __init__(self, graph: object) -> None:
        self._graph = graph

    def astream(self, *args: object, **kwargs: object):
        inner = self._graph.astream(*args, **kwargs)

        async def _filtered():
            async for item in inner:
                if not _is_tool_token(item):
                    yield item

        return _filtered()


# ---------------------------------------------------------------------------
# Lauki Voice Agent
# ---------------------------------------------------------------------------

class LaukiAgent(Agent):
    """Lauki Phones voice agent with session-based conversation memory."""

    def __init__(self, thread_id: str) -> None:
        super().__init__(
            instructions=(
                "You are the Lauki Phones customer support voice assistant."
            ),
            llm=lk_langchain.LLMAdapter(
                graph=SpeechOnlyGraph(lauki_agent),
                config={
                    "configurable": {
                        "thread_id": thread_id
                    }
                },
            ),
        )


# ---------------------------------------------------------------------------
# LiveKit Server
# ---------------------------------------------------------------------------

server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: agents.JobContext):
    logger.info("Starting Lauki voice agent session.")

    # Generate a unique ID for this voice session.
    # LangGraph uses this ID to keep each customer's conversation separate.
    thread_id = f"lauki-{uuid.uuid4().hex}"

    logger.info("Created conversation thread: %s", thread_id)

    session = AgentSession(
        stt=inference.STT(
            model=settings.stt_model,
            language=settings.stt_language,
        ),
        tts=inference.TTS(
            model=settings.tts_model,
            voice=settings.tts_voice,
        ),
        turn_handling=TurnHandlingOptions(
            turn_detection=inference.TurnDetector(),
            endpointing={
                "mode": "fixed",
                "min_delay": 0.5,
                "max_delay": 6.0,
            },
        ),
    )

    try:
        await session.start(
            agent=LaukiAgent(thread_id=thread_id),
            room=ctx.room,
        )

        logger.info("Lauki voice agent connected successfully.")

        logger.info("Generating initial greeting.")

        await session.generate_reply(
            user_input=(
                "Greet the user as Lauki Phone's customer assistant "
                "and ask how you can help."
            )
        )

        logger.info("Initial greeting generated successfully.")

    except Exception:
        logger.exception(
            "An error occurred during the voice agent session."
        )
        raise


# ---------------------------------------------------------------------------
# Run Server
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logger.info("Launching Lauki voice agent server.")
    agents.cli.run_app(server)
