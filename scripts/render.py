#!/usr/bin/env python3
"""Render a vertical video from clips or images in a project folder.

Usage:
    python3 scripts/render.py projects/example

Supported project contents:
- Video clips: .mp4, .mov, .webm, .mkv (sorted by filename)
- Images: .jpg, .jpeg, .png, .webp (shown for 3 seconds each)
- Optional audio: .mp3, .wav, .m4a, .aac, .ogg (first file by filename)

If the project has no media, a 5-second test video is generated so the
GitHub Actions pipeline can be verified.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".ogg"}
WIDTH = 1080
HEIGHT = 1920
FPS = 30


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True)


def normalize_video(source: Path, destination: Path) -> None:
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(source),
            "-vf",
            (
                f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                f"crop={WIDTH}:{HEIGHT},fps={FPS},format=yuv420p"
            ),
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            str(destination),
        ]
    )


def normalize_image(source: Path, destination: Path, duration: int = 3) -> None:
    run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-t",
            str(duration),
            "-i",
            str(source),
            "-vf",
            (
                f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                f"crop={WIDTH}:{HEIGHT},fps={FPS},format=yuv420p"
            ),
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            str(destination),
        ]
    )


def make_test_video(destination: Path) -> None:
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"gradients=s={WIDTH}x{HEIGHT}:r={FPS}:d=5:c0=0x1e3a8a:c1=0x7c3aed:c2=0xec4899",
            "-vf",
            (
                "drawtext=text='Luna Video Render':fontcolor=white:fontsize=72:"
                "x=(w-text_w)/2:y=(h-text_h)/2-60,"
                "drawtext=text='Render pertama berhasil':fontcolor=white:fontsize=42:"
                "x=(w-text_w)/2:y=(h-text_h)/2+40,format=yuv420p"
            ),
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            str(destination),
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project", help="Project folder, for example projects/example")
    parser.add_argument("--output-dir", default="renders")
    args = parser.parse_args()

    project = Path(args.project)
    if not project.is_dir():
        print(f"Project folder not found: {project}", file=sys.stderr)
        return 1

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"{project.name}.mp4"

    videos = sorted(
        path for path in project.iterdir() if path.suffix.lower() in VIDEO_EXTENSIONS
    )
    images = sorted(
        path for path in project.iterdir() if path.suffix.lower() in IMAGE_EXTENSIONS
    )
    audios = sorted(
        path for path in project.iterdir() if path.suffix.lower() in AUDIO_EXTENSIONS
    )

    with tempfile.TemporaryDirectory() as temp_name:
        temp = Path(temp_name)
        segments: list[Path] = []

        for index, source in enumerate(videos):
            segment = temp / f"segment-{index:03d}.mp4"
            normalize_video(source, segment)
            segments.append(segment)

        if not segments:
            for index, source in enumerate(images):
                segment = temp / f"segment-{index:03d}.mp4"
                normalize_image(source, segment)
                segments.append(segment)

        if not segments:
            make_test_video(output)
            print(f"Rendered test video: {output}")
            return 0

        concat_file = temp / "concat.txt"
        concat_file.write_text(
            "".join(f"file '{segment.resolve()}'\n" for segment in segments),
            encoding="utf-8",
        )
        silent_video = temp / "silent.mp4"
        run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-c",
                "copy",
                str(silent_video),
            ]
        )

        if audios:
            run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(silent_video),
                    "-i",
                    str(audios[0]),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-shortest",
                    str(output),
                ]
            )
        else:
            run(["ffmpeg", "-y", "-i", str(silent_video), "-c", "copy", str(output)])

    print(f"Rendered: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
