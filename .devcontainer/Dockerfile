FROM python:3.11-slim-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# This image is python:3.11-slim-bookworm. The non-root user "dev" is created below with
# home /home/dev, and Claude Code stores its login under $HOME, so the config directory is /home/dev/.claude.
# If the base image or user changes, check the home path with `echo $HOME` and update this line,
# the volume target in devcontainer.json, and CLAUDE_CONFIG_DIR together.
RUN useradd -m -s /bin/bash dev \
    && mkdir -p /home/dev/.claude \
    && chown dev:dev /home/dev/.claude

USER dev