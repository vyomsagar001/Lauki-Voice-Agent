
import logging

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

# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


def _is_tool_token(item: object) -> bool:
    """True for the (ToolMessage, metadata) pairs astream emits from the tools node."""
    return isinstance(item, tuple) and len(item) == 2 and isinstance(item[0], ToolMessage)


class SpeechOnlyGraph:
    """Wraps the graph so tool return values never reach TTS."""

    def __init__(self, graph: object) -> None:
        self._graph = graph

    def astream(self, *args: object, **kwargs: object):
        inner = self._graph.astream(*args, **kwargs)

        async def _filtered():
            async for item in inner:
                if not _is_tool_token(item):
                    yield item

        return _filtered()


class LaukiAgent(Agent):
    """Lauki Phones voice agent backed by a LangChain agent graph."""

    def __init__(self) -> None:
        super().__init__(
            instructions="You are the Lauki Phones customer support voice assistant.",
            llm=lk_langchain.LLMAdapter(graph=SpeechOnlyGraph(lauki_agent)),
        )


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: agents.JobContext):
    logger.info("Starting Lauki voice agent session.")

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
        await session.start(agent=LaukiAgent(), room=ctx.room)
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
        logger.exception("An error occurred during the voice agent session.")
        raise


if __name__ == "__main__":
    logger.info("Launching Lauki voice agent server.")
    agents.cli.run_app(server)
