#!/usr/bin/env bash
set -euo pipefail
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-venv ca-certificates
if ! id colab-agent >/dev/null 2>&1; then
  useradd --create-home --shell /bin/bash colab-agent
fi
python3 -m venv /opt/colab-cli
/opt/colab-cli/bin/python -m pip install --upgrade pip
/opt/colab-cli/bin/python -m pip install google-colab-cli==0.7.5
/opt/colab-cli/bin/colab version
