#!/usr/bin/env python3
"""MP3 to M4B Audiobook Converter"""

import os
import re
import subprocess
import sys
import tempfile


# ── ffmpeg / ffprobe helpers ──────────────────────────────────────────────────

def check_ffmpeg():
    for tool in ("ffmpeg", "ffprobe"):
        try:
            subprocess.run([tool, "-version"], capture_output=True, check=True)
        except FileNotFoundError:
            print(f"Error: '{tool}' not found in PATH.")
            print("Install ffmpeg: https://ffmpeg.org/download.html")
            sys.exit(1)


def get_duration(path):
    """Return duration in seconds (float) via ffprobe."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture_output=True,
        text=True,
    )
    raw = result.stdout.strip()
    if not raw:
        raise ValueError(f"ffprobe could not read duration for: {path}")
    return float(raw)


# ── sorting ───────────────────────────────────────────────────────────────────

def natural_key(s):
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r"(\d+)", s)]


# ── input collection ──────────────────────────────────────────────────────────

def collect_mp3s():
    while True:
        folder = input("\nEnter path to folder containing MP3 files: ").strip()
        folder = os.path.expanduser(folder)
        if not os.path.isdir(folder):
            print(f"  Folder not found: {folder}")
            continue
        files = sorted(
            [f for f in os.listdir(folder) if f.lower().endswith(".mp3")],
            key=natural_key,
        )
        if not files:
            print("  No .mp3 files found in that folder.")
            continue
        print(f"\nFound {len(files)} MP3 file(s) (in order):")
        for i, f in enumerate(files, 1):
            print(f"  {i}. {f}")
        return folder, [os.path.join(folder, f) for f in files]


# ── metadata prompts ──────────────────────────────────────────────────────────

def prompt_metadata():
    print("\n--- Metadata ---")
    title = ""
    while not title:
        title = input("Title (required): ").strip()
        if not title:
            print("  Title is required.")

    author = input("Author/Artist (press Enter to skip): ").strip()
    album  = input("Album (press Enter to skip): ").strip()
    genre  = input("Genre (press Enter to skip): ").strip()

    year = ""
    while True:
        year = input("Year (press Enter to skip): ").strip()
        if not year or re.fullmatch(r"\d{4}", year):
            break
        print("  Year must be a 4-digit number.")

    cover = ""
    while True:
        cover = input("Cover art path (press Enter to skip): ").strip()
        cover = os.path.expanduser(cover)
        if not cover:
            break
        if not os.path.isfile(cover):
            print(f"  File not found: {cover}")
            cover = ""
            continue
        if not cover.lower().endswith((".jpg", ".jpeg", ".png")):
            print("  Cover art must be a .jpg or .png file.")
            cover = ""
            continue
        break

    return {
        "title":  title,
        "artist": author,
        "album":  album,
        "genre":  genre,
        "year":   year,
        "cover":  cover,
    }


# ── chapter generation ────────────────────────────────────────────────────────

def clean_chapter_name(filename):
    name = os.path.splitext(os.path.basename(filename))[0]
    # strip leading track numbers like "01_", "01-", "01 "
    name = re.sub(r"^\d+[\s_\-\.]+", "", name)
    # replace underscores/hyphens with spaces and title-case
    name = re.sub(r"[_\-]+", " ", name).strip()
    return name if name else os.path.splitext(os.path.basename(filename))[0]


def seconds_to_ts(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def build_chapters(mp3_paths):
    chapters = []
    offset = 0.0
    for path in mp3_paths:
        name = clean_chapter_name(path)
        chapters.append({"name": name, "start": offset})
        try:
            offset += get_duration(path)
        except ValueError as e:
            print(f"  Error: {e}")
            sys.exit(1)
    return chapters, offset


def maybe_edit_chapters(chapters):
    print("\n--- Chapters (auto-generated) ---")
    for i, ch in enumerate(chapters, 1):
        print(f"  {i}. {ch['name']:<30} {seconds_to_ts(ch['start'])}")

    answer = input("\nWould you like to manually edit the chapter names? (y/N): ").strip().lower()
    if answer == "y":
        print()
        for ch in chapters:
            replacement = input(f"  '{ch['name']}' → (Enter to keep): ").strip()
            if replacement:
                ch["name"] = replacement
    return chapters


# ── ffmetadata file ───────────────────────────────────────────────────────────

def write_ffmetadata(metadata, chapters, total_duration, tmp_path):
    lines = [";FFMETADATA1\n"]
    if metadata["title"]:
        lines.append(f"title={metadata['title']}\n")
    if metadata["artist"]:
        lines.append(f"artist={metadata['artist']}\n")
    if metadata["album"]:
        lines.append(f"album={metadata['album']}\n")
    if metadata["genre"]:
        lines.append(f"genre={metadata['genre']}\n")
    if metadata["year"]:
        lines.append(f"date={metadata['year']}\n")

    for i, ch in enumerate(chapters):
        start_ms = int(ch["start"] * 1000)
        if i + 1 < len(chapters):
            end_ms = int(chapters[i + 1]["start"] * 1000)
        else:
            end_ms = int(total_duration * 1000)
        lines.append("\n[CHAPTER]\n")
        lines.append("TIMEBASE=1/1000\n")
        lines.append(f"START={start_ms}\n")
        lines.append(f"END={end_ms}\n")
        lines.append(f"title={ch['name']}\n")

    with open(tmp_path, "w", encoding="utf-8") as f:
        f.writelines(lines)


# ── concat list file ──────────────────────────────────────────────────────────

def write_concat_list(mp3_paths, tmp_path):
    with open(tmp_path, "w", encoding="utf-8") as f:
        for p in mp3_paths:
            # ffmpeg concat demuxer uses backslash escaping inside single-quoted paths
            escaped = p.replace("\\", "\\\\").replace("'", "\\'")
            f.write(f"file '{escaped}'\n")


# ── output filename ───────────────────────────────────────────────────────────

def make_output_filename(title, folder):
    safe = re.sub(r"[^\w\s-]", "", title)
    safe = re.sub(r"\s+", "_", safe).strip("_")
    return os.path.join(os.path.abspath(folder), f"{safe}.m4b")


# ── conversion ────────────────────────────────────────────────────────────────

def convert(mp3_paths, metadata, chapters, total_duration, output_path):
    print(f"\nConverting {len(mp3_paths)} file(s) into {os.path.basename(output_path)}...")

    with tempfile.TemporaryDirectory() as tmpdir:
        concat_list = os.path.join(tmpdir, "concat.txt")
        meta_file   = os.path.join(tmpdir, "meta.txt")

        write_concat_list(mp3_paths, concat_list)
        write_ffmetadata(metadata, chapters, total_duration, meta_file)

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", concat_list,
            "-i", meta_file,
        ]

        input_index = 2  # next available input index
        if metadata["cover"]:
            cmd += ["-i", metadata["cover"]]
            cover_index = input_index
            input_index += 1

        # map audio
        cmd += ["-map", "0:a"]

        # map cover art if provided
        if metadata["cover"]:
            cmd += ["-map", f"{cover_index}:v"]
            cmd += ["-disposition:v:0", "attached_pic"]

        # copy metadata from meta_file
        cmd += ["-map_metadata", "1"]

        # encoding
        cmd += ["-c:a", "aac", "-b:a", "128k"]
        if metadata["cover"]:
            cmd += ["-c:v", "copy"]

        cmd += [output_path]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print("\nffmpeg error:")
            print(result.stderr)
            sys.exit(1)

    print(f"\n✓ Done! Output saved to: {output_path}")


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    print("=== MP3 to M4B Audiobook Converter ===")
    check_ffmpeg()

    folder, mp3_paths = collect_mp3s()
    metadata = prompt_metadata()

    chapters, total_duration = build_chapters(mp3_paths)
    chapters = maybe_edit_chapters(chapters)

    output_path = make_output_filename(metadata["title"], folder)
    convert(mp3_paths, metadata, chapters, total_duration, output_path)


if __name__ == "__main__":
    main()
