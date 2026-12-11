#!/bin/bash
cd "$(dirname "$0")"
export HOME="$PWD/.ailab-home"; mkdir -p "$HOME"
export PATH="$PWD/.venv/bin:$PATH"
export FUNCTIONS_WORKER_RUNTIME=python
export AzureWebJobsStorage="${AzureWebJobsStorage:-UseDevelopmentStorage=true}"
for lib in /usr/local/lib/ailab/ailab-loopback-*.so; do [ -f "$lib" ] && export LD_PRELOAD="$lib"; done
exec ./.ailab-func-tools/node_modules/.bin/func start --port "${PORT:-7071}" </dev/null
