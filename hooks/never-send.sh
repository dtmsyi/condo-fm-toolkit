#!/usr/bin/env bash
# Copyright 2026 David Ta
# SPDX-License-Identifier: Apache-2.0
# PreToolUse hook: reads the tool call as JSON on stdin; exit 2 blocks it.
# Fails closed: if python3 is missing, block rather than let a send through.
if ! command -v python3 >/dev/null 2>&1; then
  echo "never-send: blocked (python3 not found, so the guard cannot run). Failing closed." >&2
  exit 2
fi
exec python3 "$(dirname "$0")/never_send.py"
