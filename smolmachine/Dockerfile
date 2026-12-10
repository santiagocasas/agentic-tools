FROM --platform=linux/amd64 ghcr.io/anomalyco/opencode@sha256:44d760ed66aa5c43097da325b604347ed03f7e387d5fa3298585e4959e4f614b

RUN apk add --no-cache ca-certificates curl git jq python3 py3-pip

# This image contains only public configuration. Bind credentials on the host
# when creating a machine from the packed artifact.
COPY opencode.json /root/.config/opencode/opencode.json
COPY BUILD_MARKER /opt/opencode-smolmachine-build

WORKDIR /workspace
ENTRYPOINT ["opencode"]
CMD ["--version"]
