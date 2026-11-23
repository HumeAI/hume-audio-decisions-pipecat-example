# Pipecat voice agent with Hume Audio Decisions

A Pipecat voice agent that you talk to from the terminal. When you stop speaking, the bot asks the [Audio Decisions API](https://dev.hume.ai/audio-decisions/docs/overview) whether you sound frustrated, and the LLM sees the answer beside your transcript. The [Pipecat integration page](https://dev.hume.ai/audio-decisions/docs/integrations/pipecat) describes the Pipecat classes the bot uses.

## Prerequisites

1. macOS 14 or later on Apple silicon, or Linux on x86-64 or ARM64 with glibc 2.28 or later.
2. Python 3.11 to 3.14. [uv](https://docs.astral.sh/uv/) installs the version in `.python-version` for you.
3. [PortAudio](https://www.portaudio.com/), which PyAudio needs to reach your microphone and speakers. PyAudio builds from source on macOS and Linux, so install PortAudio before the dependencies. On macOS, run `brew install portaudio`. On Debian or Ubuntu, which also need a C compiler, the Python headers and the `venv` module, run `sudo apt-get install build-essential portaudio19-dev python3-dev python3-venv`.
4. An API key from the [API keys page](https://cloud.hume.ai/settings/organization/api-keys) of the Hume Platform. Your organization needs access to the Audio Decisions API. If requests return 403, request access through the [contact form](https://www.hume.ai/contact-form).
5. An [OpenAI API key](https://platform.openai.com/api-keys).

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

## Development

1. `uv run ruff format --check` checks formatting, and `uv run ruff format` applies it.
2. `uv run ruff check` lints.
3. `uv run mypy .` type checks.

## License

[MIT](LICENSE)
