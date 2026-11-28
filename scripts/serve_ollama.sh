#!/usr/bin/env bash
# A private Ollama server with the settings used for every run: one request at a time and one model loaded,
# so that an answer never depends on other requests in the same batch. The study used Ollama 0.40.16.
#   OLLAMA_BIN=/path/to/ollama OLLAMA_MODELS=/path/to/models scripts/serve_ollama.sh
# Then, in another terminal: ollama pull qwen3-vl:8b-instruct-q8_0 (and -q4_K_M for the 4-bit run).
# Every config pins the model digest; a run refuses to start if the pulled model differs.
export OLLAMA_HOST=127.0.0.1:11434
export OLLAMA_NUM_PARALLEL=1
export OLLAMA_MAX_LOADED_MODELS=1
export OLLAMA_MODELS="${OLLAMA_MODELS:-$HOME/.ollama/models}"
exec "${OLLAMA_BIN:-ollama}" serve
