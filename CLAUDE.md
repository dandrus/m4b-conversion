# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A standalone Python 3 CLI tool that converts a folder of MP3 files into a single M4B audiobook file with embedded chapters, metadata, and optional cover art.

**Runtime dependencies** (must be in PATH): `ffmpeg` and `ffprobe`

## Running the Script

```bash
python3 mp3_to_m4b_covert.py
```

No build step, no package manager, no virtual environment required. Uses Python 3 standard library only (`subprocess`, `os`, `re`, `sys`, `tempfile`).

## Architecture

The script is fully interactive — all input is collected via prompts, no CLI arguments. The `main()` function orchestrates a linear pipeline:

1. **Verify** `ffmpeg`/`ffprobe` are installed
2. **Collect** MP3s from a user-specified folder (natural-sorted: `01_`, `02_`, ...)
3. **Prompt** for metadata: title (required), artist, album, genre, year, cover art path
4. **Build chapters** by querying each file's duration via `ffprobe`, computing cumulative start times, and extracting names from filenames
5. **Optionally** let the user edit chapter names interactively
6. **Convert** via ffmpeg: concat demuxer → AAC 128k → embed chapters + metadata + cover art → output `.m4b` to source directory

## Key Technical Details

- **Concatenation**: Uses ffmpeg's concat *demuxer* (not concat filter) — input list written to a temp file
- **Chapters**: Encoded in milliseconds with `TIMEBASE=1/1000` in FFMETADATA1 format
- **Cover art**: Embedded with `attached_pic` stream disposition
- **Output filename**: Derived from title — special chars stripped, spaces → underscores
- **Temp files**: ffmetadata and concat list go to `tempfile.mkdtemp()` and are cleaned up after conversion

## Requirements Spec

`prompt.MD` contains the original feature specification including validation rules, expected interaction flow, and error handling requirements. Consult it when adding features or changing behavior.
