FROM mcr.microsoft.com/dotnet/sdk:10.0

ENV DEBIAN_FRONTEND=noninteractive

ARG MONOGAME_VERSION=3.6
ARG OPENCODE_VERSION=2.6.7

# System dependencies
RUN apt-get update && \
    echo "ttf-mscorefonts-installer msttcorefonts/accepted-mscorefonts-eula select true" \
        | debconf-set-selections && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        git \
        jq \
        mono-complete \
        mono-xbuild \
        ttf-mscorefonts-installer \
    && rm -rf /var/lib/apt/lists/*

# Install legacy MonoGame 3.6 SDK
RUN curl -fL \
    "https://github.com/MonoGame/MonoGame/releases/download/v${MONOGAME_VERSION}/monogame-sdk.run" \
    -o /tmp/monogame-sdk.run \
    && chmod +x /tmp/monogame-sdk.run \
    && /tmp/monogame-sdk.run \
    && rm -f /tmp/monogame-sdk.run

# Configure the existing Ubuntu user
ENV HOME=/home/ubuntu \
    DOTNET_CLI_HOME=/home/ubuntu \
    DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 \
    DOTNET_NOLOGO=1 \
    PATH=/home/ubuntu/.opencode/bin:${PATH}

# Install OpenCode as the Ubuntu user
USER ubuntu

RUN curl -fsSL https://opencode.ai/v2/install | \
    bash -s -- --version "${OPENCODE_VERSION}" --no-modify-path \
    && opencode --version

WORKDIR /workspace

CMD ["opencode"]
