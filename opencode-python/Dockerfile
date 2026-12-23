FROM ubuntu:24.04

ARG OPENCODE_VERSION=2.6.7

ENV DEBIAN_FRONTEND=noninteractive \
    UV_CACHE_DIR=/home/ubuntu/.cache/uv \
    PATH=/home/ubuntu/.local/bin:/home/ubuntu/.opencode/bin:${PATH} \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Reuse the Ubuntu image's existing user.
RUN id ubuntu && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        bash \
        build-essential \
        ca-certificates \
        curl \
        git \
        python3 \
        python3-dev \
        python3-venv \
        ripgrep \
        tar \
    && rm -rf /var/lib/apt/lists/*

# Install uv.
COPY --from=ghcr.io/astral-sh/uv:latest \
    /uv /uvx /usr/local/bin/

USER ubuntu
WORKDIR /workspace

# Install OpenCode as the Ubuntu user
USER ubuntu

RUN curl -fsSL https://opencode.ai/v2/install | \
    bash -s -- --version "${OPENCODE_VERSION}" --no-modify-path \
    && opencode --version

WORKDIR /workspace

CMD ["opencode"]

