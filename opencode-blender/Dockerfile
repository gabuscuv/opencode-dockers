
# ============================================================
# OpenCode + Blender MCP Sandbox
# Base: Ubuntu 24.04 LTS
# Architecture: x86_64
# ============================================================

FROM ubuntu:24.04

# ------------------------------------------------------------
# Build arguments
# ------------------------------------------------------------

ARG UID=1000
ARG GID=1000

ARG OPENCODE_VERSION=latest
ARG BLENDER_VERSION=4.5.17
ARG BLENDER_SHA256

ARG BLENDER_MCP_VERSION=latest
ARG UV_VERSION=latest

# ------------------------------------------------------------
# Environment
# ------------------------------------------------------------

ENV DEBIAN_FRONTEND=noninteractive

ENV HOME=/home/ubuntu

ENV PATH="/home/ubuntu/.opencode/bin:/opt/uv/tools/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

ENV UV_TOOL_DIR=/opt/uv/tools
ENV UV_TOOL_BIN_DIR=/usr/local/bin
ENV UV_PYTHON_INSTALL_DIR=/opt/uv/python
ENV UV_CACHE_DIR=/opt/uv/cache

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

ENV BLENDER_USER_CONFIG=/home/ubuntu/.config/blender

ENV DISPLAY=:99

# ------------------------------------------------------------
# 1. System dependencies
# ------------------------------------------------------------

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        wget \
        gnupg \
        xz-utils \
        tar \
        gzip \
        git \
        which \
        passwd \
        procps \
        iproute2 \
        iputils-ping \
        hostname \
        util-linux \
        build-essential \
        python3 \
        python3-pip \
        python3-venv \
        python3-dev \
        libstdc++6 \
        zlib1g \
        libx11-6 \
        libxext6 \
        libxrender1 \
        libxfixes3 \
        libxcursor1 \
        libxi6 \
        libxinerama1 \
        libxrandr2 \
        libxxf86vm1 \
        libxcb1 \
        libxkbcommon0 \
        libsm6 \
        libice6 \
        libgl1 \
        libegl1 \
        libglx0 \
        libglib2.0-0 \
        libdbus-1-3 \
        libfontconfig1 \
        libfreetype6 \
        libxcomposite1 \
        libxdamage1 \
        libxkbcommon-x11-0 \
        xvfb \
        xauth \
        x11-utils \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------
# 2. Prepare installation directories and permissions
# ------------------------------------------------------------

RUN id ubuntu && \
    mkdir -p \
        /workspace \
        /opt/blender \
        /opt/scripts \
        /opt/opencode-defaults \
        /opt/uv/tools \
        /opt/uv/python \
        /opt/uv/cache \
        /home/ubuntu/.config/opencode \
        /home/ubuntu/.local/share/opencode \
        /home/ubuntu/.local/state/opencode \
        /home/ubuntu/.config/blender \
    && chown -R ubuntu:ubuntu \
        /home/ubuntu \
        /workspace

# ------------------------------------------------------------
# 3. Install OpenCode CLI
# ------------------------------------------------------------

USER ubuntu
RUN curl -fsSL https://opencode.ai/install | bash \
    && opencode --version

USER root

# ------------------------------------------------------------
# 4. Install uv
# ------------------------------------------------------------

RUN curl -fsSL https://astral.sh/uv/install.sh \
        -o /tmp/install-uv.sh && \
    UV_INSTALL_DIR=/usr/local/bin sh /tmp/install-uv.sh && \
    rm -f /tmp/install-uv.sh && \
    uv --version

# ------------------------------------------------------------
# 5. Install managed Python 3.11
# ------------------------------------------------------------

ENV UV_PYTHON_PREFERENCE=only-managed

RUN uv python install 3.11 && \
    uv python find 3.11

# ------------------------------------------------------------
# 6. Install Blender 4.5 LTS
# ------------------------------------------------------------

RUN test -n "${BLENDER_SHA256}" || \
        (echo "ERROR: BLENDER_SHA256 is required" && exit 1)

RUN curl -fL \
        "https://download.blender.org/release/Blender4.5/blender-${BLENDER_VERSION}-linux-x64.tar.xz" \
        -o /tmp/blender.tar.xz && \
    echo "${BLENDER_SHA256}  /tmp/blender.tar.xz" | sha256sum -c - && \
    tar -xf /tmp/blender.tar.xz \
        --directory /opt/blender \
        --strip-components=1 && \
    rm -f /tmp/blender.tar.xz && \
    ln -s /opt/blender/blender /usr/local/bin/blender && \
    blender --version

# ------------------------------------------------------------
# 7. Install Blender MCP server
# ------------------------------------------------------------

RUN if [ "${BLENDER_MCP_VERSION}" = "latest" ]; then \
        uv tool install --python 3.11 mcp-for-blender; \
    else \
        uv tool install --python 3.11 \
            "mcp-for-blender==${BLENDER_MCP_VERSION}"; \
    fi && \
    mcp-for-blender --help

# ------------------------------------------------------------
# 8. Install Blender MCP addon
# ------------------------------------------------------------

RUN set -eux; \
    BLENDER_SERIES="${BLENDER_VERSION%.*}"; \
    ADDON_DIR="/opt/blender/${BLENDER_SERIES}/scripts/addons"; \
    mkdir -p "${ADDON_DIR}"; \
    BLENDERMCP_ADDONS_DIR="${ADDON_DIR}" \
        mcp-for-blender install-addon; \
    test -f "${ADDON_DIR}/blender_mcp.py"; \
    chmod -R a+rX /opt/blender


ENV PATH="/opt/uv/bin:/opt/uv/tools/mcp-for-blender/bin:${PATH}"

# ------------------------------------------------------------
# 9. OpenCode default configuration
# ------------------------------------------------------------

RUN cat > /opt/opencode-defaults/opencode.json <<'EOF'
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "blender-mcp": {
      "type": "local",
      "command": ["mcp-for-blender"],
      "enabled": true,
      "environment": {
        "BLENDER_HOST": "127.0.0.1",
        "BLENDER_PORT": "9876",
        "BLENDER_MCP_SAFE_MODE": "1"
      }
    }
  }
}
EOF

# ------------------------------------------------------------
# 10. Copy application scripts
# ------------------------------------------------------------

COPY blender/init_blender.py /opt/scripts/init_blender.py

COPY scripts/entrypoint.sh /opt/scripts/entrypoint.sh

RUN chmod 0555 /opt/scripts/entrypoint.sh && \
    chmod 0444 /opt/scripts/init_blender.py && \
    chmod 0444 /opt/opencode-defaults/opencode.json && \
    chown -R root:root \
        /opt/scripts \
        /opt/opencode-defaults \
        /opt/blender \
        /opt/uv

RUN install -d -o 1000 -g 1000 \
    /home/ubuntu/.local/share/opencode \
    /home/ubuntu/.local/state/opencode \
    /home/ubuntu/.config/blender

# ------------------------------------------------------------
# 12. Runtime environment
# ------------------------------------------------------------

ENV UV_OFFLINE=1

ENV BLENDER_HOST=127.0.0.1
ENV BLENDER_PORT=9876

ENV BLENDER_MCP_SAFE_MODE=1

ENV RESOLUTION=1280x720x24

WORKDIR /workspace

USER ubuntu:ubuntu

ENTRYPOINT ["/opt/scripts/entrypoint.sh"]

