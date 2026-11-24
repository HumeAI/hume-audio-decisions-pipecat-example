import asyncio
import os
import sys

from dotenv import load_dotenv
from loguru import logger
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.classifiers.base_classifier import (
    ChoiceQuestion,
    ScoreQuestion,
    YesNoQuestion,
)
from pipecat.classifiers.hume.audio_decisions.classifier import HumeAudioClassifier
from pipecat.expressive.perception import format_perception
from pipecat.expressive.policy import ExpressionPolicy
from pipecat.expressive.processors.perception_reader import (
    PerceptionQuestion,
    PerceptionReader,
    PerceptionSource,
)
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import (
    PipelineParams,
    PipelineWorker,
    ProcessorUnusablePolicy,
)
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregator,
    LLMUserAggregatorParams,
    UserTurnStoppedMessage,
)
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.services.openai.stt import OpenAISTTService
from pipecat.services.openai.tts import OpenAITTSService
from pipecat.transports.local.audio import (
    LocalAudioTransport,
    LocalAudioTransportParams,
)
from pipecat.turns.user_stop import BaseUserTurnStopStrategy
from pipecat.workers.runner import WorkerRunner

SYSTEM_INSTRUCTION = (
    "You are a helpful assistant in a voice conversation. Your responses will be "
    "spoken aloud, so avoid emojis, bullet points, or other formatting that can't be "
    "spoken. Keep your responses brief."
)


async def log_turn(
    aggregator: LLMUserAggregator,
    strategy: BaseUserTurnStopStrategy | None,
    message: UserTurnStoppedMessage,
) -> None:
    if not message.content:
        return
    reading = (
        format_perception(message.perception) if message.perception else "(no reading)"
    )
    logger.info(f"User: {reading} {message.content}")


async def main() -> None:
    load_dotenv()

    # Pipecat's DEBUG logs would bury the readings.
    logger.remove()
    logger.add(sys.stderr, level="INFO")

    transport = LocalAudioTransport(
        LocalAudioTransportParams(audio_in_enabled=True, audio_out_enabled=True)
    )

    stt = OpenAISTTService(api_key=os.environ["OPENAI_API_KEY"])

    hume = PerceptionSource(
        classifier=HumeAudioClassifier(api_key=os.environ["HUME_API_KEY"]),
        questions={
            "frustration": PerceptionQuestion(
                question=YesNoQuestion(
                    instructions="Does the speaker sound frustrated?"
                ),
                description=(
                    "Estimated share of raters who would say the user sounded "
                    "frustrated, from 0 to 1."
                ),
            ),
            "speakers": PerceptionQuestion(
                question=ChoiceQuestion(
                    instructions="How many distinct speakers are there?",
                    options={
                        "one": None,
                        "two": None,
                        "three_or_more": None,
                    },
                ),
                description=(
                    "How many distinct voices were in the user's audio, with how "
                    "likely each count is."
                ),
            ),
            "intelligibility": PerceptionQuestion(
                question=ScoreQuestion(
                    instructions=(
                        "How much of the speaker's speech can a listener understand?"
                    ),
                    levels=["Almost none", "Some", "Most", "All"],
                ),
                description=(
                    "How much of the user's speech a listener could understand, as a "
                    "position on a scale from 0 (almost none) to 3 (all). It is a "
                    "measure, not a confidence, so a low value is a real reading."
                ),
            ),
        },
        timeout=2.0,
    )
    reader = PerceptionReader(sources=[hume])

    llm = OpenAILLMService(
        api_key=os.environ["OPENAI_API_KEY"],
        settings=OpenAILLMService.Settings(system_instruction=SYSTEM_INSTRUCTION),
    )

    tts = OpenAITTSService(api_key=os.environ["OPENAI_API_KEY"])

    context = LLMContext()
    # The reader cuts a clip for Hume each time this VAD reports the end of speech.
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(vad_analyzer=SileroVADAnalyzer()),
    )
    user_aggregator.add_event_handler("on_user_turn_stopped", log_turn)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            reader,
            user_aggregator,
            llm,
            tts,
            transport.output(),
            assistant_aggregator,
        ]
    )

    worker = PipelineWorker(
        pipeline,
        params=PipelineParams(
            # Without expressive conversation, the readings never reach the LLM.
            enable_expressive_conversation=True,
            # OpenAI TTS performs no expression tags, so Pipecat warns at startup
            # that the policy's tags aren't taught. The guidance still reaches the LLM.
            expression_policy=ExpressionPolicy(
                guidance=[
                    "If frustration is 0.6 or above, acknowledge once that the user "
                    "sounds frustrated, then focus on helping.",
                    "If speakers is two or three_or_more at 0.5 or above, someone "
                    "near the user may be talking too: answer only what the user "
                    "asked you, and if the words seem meant for someone else, ask "
                    "whether they're talking to you.",
                    "If intelligibility is below 1.5, the transcription may be wrong: "
                    "say back what you heard and ask the user to confirm or repeat it "
                    "before acting on it.",
                ],
            ),
        ),
        processor_unusable_policy=ProcessorUnusablePolicy.END,
    )

    runner = WorkerRunner()
    await runner.add_workers(worker)

    context.add_message(
        {"role": "developer", "content": "Please introduce yourself to the user."}
    )
    await worker.queue_frames([LLMRunFrame()])

    await runner.run()


if __name__ == "__main__":
    asyncio.run(main())
