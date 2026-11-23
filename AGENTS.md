# Agent instructions

Before writing code that calls the Audio Decisions API, read https://dev.hume.ai/audio-decisions/docs/for-coding-agents.md. For any other Audio Decisions page, find it in https://dev.hume.ai/audio-decisions/llms.txt and fetch its Markdown by adding .md to the page URL. The Pipecat integration is described at https://dev.hume.ai/audio-decisions/docs/integrations/pipecat.md.

## Commands

1. `uv sync` installs the bot's dependencies and the development tools. PyAudio builds from source, so install the system packages listed under Prerequisites in `README.md` first.
2. `uv run bot.py` starts the bot. It reads `HUME_API_KEY` and `OPENAI_API_KEY` from the environment or from `.env`.
3. `uv run ruff format --check`, `uv run ruff check` and `uv run mypy .` are the checks CI runs.

## Rules

1. `requirements.txt` is exported from `uv.lock` for pip users, and CI fails when the two differ. After any change to `uv.lock`, run:

   ```bash
   uv export --locked --format requirements-txt --no-dev --no-hashes --output-file requirements.txt
   ```

2. Fix the code rather than adding `# type: ignore`, `# noqa`, or exceptions to the ruff or mypy configuration.
3. Never write an API key into the repository.
