#!/bin/bash

# Run detection for a directory of clips and emit events
# Usage: ./pipeline/run.sh "path/to/clip.mp4" STORE_ID CAMERA_ID events.jsonl
python -m pipeline.run --video "$1" --store "$2" --camera "$3" --output "$4"
