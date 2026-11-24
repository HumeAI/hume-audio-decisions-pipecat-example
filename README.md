# Audio Decisions in Pipecat

A Pipecat voice agent that you talk to from the terminal. When you stop speaking, the bot asks the [Audio Decisions API](https://dev.hume.ai/audio-decisions/docs/overview) questions about how you sound, and the LLM sees the answers beside your transcript. The [Pipecat integration page](https://dev.hume.ai/audio-decisions/docs/integrations/pipecat) describes the Pipecat classes the bot uses, and the [cookbook guide](https://dev.hume.ai/audio-decisions/cookbooks/audio-decisions-in-pipecat) walks through the code.

## Prerequisites

1. macOS 14 or later on Apple silicon, or Linux on x86-64 or ARM64 with glibc 2.28 or later.
2. Python 3.11 to 3.14. [uv](https://docs.astral.sh/uv/) installs the version in `.python-version` for you.
3. [PortAudio](https://www.portaudio.com/), which PyAudio needs to reach your microphone and speakers. PyAudio builds from source on macOS and Linux, so install PortAudio before the dependencies. On macOS, run `brew install portaudio`. On Debian or Ubuntu, which also need a C compiler, the Python headers and the `venv` module, run `sudo apt-get install build-essential portaudio19-dev python3-dev python3-venv`.
4. A microphone, and headphones so the bot doesn't hear its own voice.
5. An API key from the [API keys page](https://cloud.hume.ai/settings/organization/api-keys) of the Hume Platform. Your organization needs access to the Audio Decisions API. If requests return 403, request access through the [contact form](https://www.hume.ai/contact-form).
6. An [OpenAI API key](https://platform.openai.com/api-keys).

## Getting started

1. Clone the repository:

   ```bash
   git clone https://github.com/HumeAI/hume-audio-decisions-pipecat-example.git
   cd hume-audio-decisions-pipecat-example
   ```

2. Install the dependencies with uv:

   ```bash
   uv sync
   ```

   Or with pip, after checking that `python3 --version` reports 3.11 to 3.14:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Copy the example environment file and set both API keys in `.env`:

   ```bash
   cp .env.example .env
   ```

   A key exported in your shell takes precedence over the file.

4. Start the bot with `uv run bot.py`, or `python bot.py` in the activated environment. It introduces itself, then listens. Press Ctrl+C to stop it.

## Talking to the bot

1. Speak, then pause. When your turn ends, the terminal logs what the LLM receives: the reading, then your words, as in `User: ([frustration value=0.82],[speakers one=0.97, two=0.02],[intelligibility value=2.9]) This is the third time I've asked.`
2. The bot asks one question of each type. `frustration` is a yes or no question, and its value estimates the share of raters who would answer yes, from 0 to 1. `speakers` is a choice question about how many voices are in your audio, shown as its two likeliest options with their probabilities. Without headphones it can count the bot's own voice. `intelligibility` is a score question, shown as a position from 0 (almost none of the speech can be understood) to 3 (all of it). The `ExpressionPolicy` guidance tells the LLM what to do with each: acknowledge frustration at 0.6 or above, answer only you when a second voice is likely, and confirm what it heard when intelligibility is below 1.5.
3. `(no reading)` means the turn has no answer. Either the answer arrived more than 2 seconds after you stopped speaking, which is logged as a warning, or the request failed, which is logged as an error. `HTTP 401` in that error means the Hume API key is wrong, and `HTTP 403` means your organization lacks Audio Decisions access. The bot keeps running without readings until you fix the key.
4. Even a short reply is sent, since each clip starts up to a second before you speak, but readings are most reliable with at least 5 seconds of speech.

## How it works

1. `PerceptionSource` pairs `HumeAudioClassifier` with the questions to ask, each keyed by the name that appears in the reading.
2. `PerceptionReader` sits after speech-to-text. Each time Silero VAD reports the end of speech, it sends the clip to the API, and it holds the transcription until the answer arrives, for up to 2 seconds after you stop speaking.
3. With `enable_expressive_conversation` on, the reading goes at the head of the user's message, and Pipecat tells the LLM how to read it. The `guidance` of the `ExpressionPolicy` says what to do with each signal. OpenAI TTS performs no expression tags, so Pipecat warns at startup that the policy's tags aren't taught; the guidance still reaches the LLM.
4. `log_turn` logs each transcribed user turn with its reading.

## Adapt it

1. To ask something else, change the question in `questions`, or add more. Each name appears in the reading. See [Writing questions](https://dev.hume.ai/audio-decisions/docs/writing-questions).
2. The thresholds are in the `ExpressionPolicy` guidance. Set yours from your own calls, as in [Setting thresholds](https://dev.hume.ai/audio-decisions/docs/interpreting-answers#setting-thresholds).
3. Any Pipecat speech-to-text, LLM, or text-to-speech service can replace the OpenAI ones. With a text-to-speech service that performs expression tags, the `ExpressionPolicy` can also choose how replies are spoken, as on the [Pipecat integration page](https://dev.hume.ai/audio-decisions/docs/integrations/pipecat).

## Development

1. `uv run ruff format --check` checks formatting, and `uv run ruff format` applies it.
2. `uv run ruff check` lints.
3. `uv run mypy .` type checks.

## License

[MIT](LICENSE)
