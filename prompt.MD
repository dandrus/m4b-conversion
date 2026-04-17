# Prompt: MP3 to M4B Audiobook Converter (Python + ffmpeg)

## Overview
Write a Python command-line program that combines multiple MP3 files into a single M4B audiobook file using ffmpeg. The program should interactively prompt the user for metadata, a cover art path, and chapter information, then invoke ffmpeg to produce the final file.

---

## Requirements

### 1. ffmpeg Check
- At startup, verify that `ffmpeg` is installed and accessible in the system PATH.
- If not found, print a clear error message with instructions to install ffmpeg, then exit gracefully.

---

### 2. Input File Collection
- Ask the user for the path to a **folder** containing the MP3 files to combine.
- Validate that the folder exists and contains at least one `.mp3` file.
- Sort the MP3 files in **natural sort order** (e.g., `01-intro.mp3`, `02-chapter.mp3`) so the audiobook chapters are in the correct sequence.
- Display the detected files to the user in order before proceeding.

---

### 3. Metadata Prompts
Prompt the user for the following fields. **Required** fields must be non-empty. **Optional** fields can be skipped by pressing Enter, in which case they are omitted from the output.

| Field         | Required | Notes                              |
|---------------|----------|------------------------------------|
| Title         | Yes      | Also used as the output filename   |
| Author/Artist | No       | Skippable                          |
| Album         | No       | Skippable                          |
| Genre         | No       | Skippable                          |
| Year          | No       | Skippable; validate as a 4-digit number if provided |
| Cover Art     | No       | Path to a `.jpg` or `.png` file; validate that the file exists if provided |

---

### 4. Chapter Markers
- **Auto-generate** chapter markers from the sorted MP3 filenames by default.
  - Strip file extensions and leading track numbers/underscores (e.g., `01_Introduction.mp3` → `Introduction`).
  - Calculate each chapter's start timestamp by summing the durations of all preceding MP3 files (use `ffprobe` to get each file's duration).
- After displaying the auto-generated chapter list (name + start time), ask the user:
  > "Would you like to manually edit the chapter names? (y/N)"
- If **yes**, present each chapter name one at a time and allow the user to type a replacement or press Enter to keep the auto-generated name.
- If **no**, proceed with auto-generated names.

---

### 5. Conversion Process
Using ffmpeg, perform the following steps:

1. **Concatenate** all MP3 files into a single AAC/M4B audio stream using an ffmpeg concat demuxer input file.
2. **Embed metadata** (title, artist, album, genre, year) as ffmpeg `-metadata` flags.
3. **Embed cover art** if a valid path was provided.
4. **Embed chapter markers** using an ffmpeg metadata file (`ffmetadata` format).
5. **Output** a `.m4b` file named after the Title (with spaces replaced by underscores, special characters removed).

---

### 6. Progress & Output
- Print a clear status message when conversion begins (e.g., `"Converting X files into Title.m4b..."`).
- On success, print the full path to the output file.
- On ffmpeg error, capture and display stderr output so the user can diagnose the issue.
- Output the `.m4b` file in the **same directory** as the input MP3 folder by default.

---

### 7. Error Handling
Handle the following gracefully with informative messages:
- Input folder not found or empty
- Cover art file not found or wrong format
- Invalid year format
- ffprobe unable to read a file's duration
- ffmpeg conversion failure

---

## Example Interaction

```
=== MP3 to M4B Audiobook Converter ===

Enter path to folder containing MP3 files: /home/user/audiobook/

Found 5 MP3 files (in order):
  1. 01_Introduction.mp3
  2. 02_Chapter_One.mp3
  3. 03_Chapter_Two.mp3
  4. 04_Chapter_Three.mp3
  5. 05_Epilogue.mp3

--- Metadata ---
Title (required): The Great Adventure
Author/Artist (press Enter to skip): Jane Doe
Album (press Enter to skip): The Great Adventure
Genre (press Enter to skip): Audiobook
Year (press Enter to skip): 2024
Cover art path (press Enter to skip): /home/user/cover.jpg

--- Chapters (auto-generated) ---
  1. Introduction        00:00:00
  2. Chapter One         00:14:32
  3. Chapter Two         00:31:08
  4. Chapter Three       00:48:55
  5. Epilogue            01:05:20

Would you like to manually edit the chapter names? (y/N): n

Converting 5 files into The_Great_Adventure.m4b...

✓ Done! Output saved to: /home/user/audiobook/The_Great_Adventure.m4b
```

---

## Technical Notes
- Use `subprocess` to call `ffmpeg` and `ffprobe`.
- Use the **ffmpeg concat demuxer** (not the `concat` filter) for lossless-safe concatenation.
- Write the **ffmetadata** chapter file to a temp file using Python's `tempfile` module; clean it up after conversion.
- Use Python's `re` module to sanitize the output filename.
- No third-party libraries required beyond the Python standard library.
