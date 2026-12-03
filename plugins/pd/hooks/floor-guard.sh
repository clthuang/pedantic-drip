#!/usr/bin/env bash
# pd registers the floor through this wrapper; floor/floor-guard.sh holds the hook.
exec "$(cd "$(dirname "$0")" && pwd)/../floor/floor-guard.sh"
