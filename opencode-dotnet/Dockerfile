FROM mcr.microsoft.com/dotnet/sdk:10.0

ENV DEBIAN_FRONTEND=noninteractive

ARG OPENCODE_VERSION=2.6.7

# System dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        git \
        jq \
    && rm -rf /var/lib/apt/lists/*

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
