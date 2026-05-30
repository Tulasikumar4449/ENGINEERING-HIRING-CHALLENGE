from argparse import ArgumentParser
from pathlib import Path
from pipeline.detect import DetectionPipeline


def main() -> None:
    parser = ArgumentParser(description="Run CCTV detection and emit events.")
    parser.add_argument("--video", required=True, help="Path to the input CCTV clip")
    parser.add_argument("--store", required=True, help="Store ID from store_layout.json")
    parser.add_argument("--camera", required=True, help="Camera ID for this clip")
    parser.add_argument("--layout", default="store_layout.json", help="Path to the store layout JSON")
    parser.add_argument("--output", default="events.jsonl", help="Path to the output JSONL events file")
    args = parser.parse_args()

    pipeline = DetectionPipeline(Path(args.layout))
    pipeline.process_clip(Path(args.video), args.store, args.camera, Path(args.output))
    print(f"Generated events -> {args.output}")


if __name__ == "__main__":
    main()
