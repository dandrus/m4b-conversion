# MP3 to M4B Audiobook Converter

A command-line tool that combines a folder of MP3 files into a single M4B audiobook with embedded chapters, metadata, and optional cover art.

## Requirements

- Python 3
- [ffmpeg](https://ffmpeg.org/download.html) (includes `ffprobe`) — must be in your PATH

## Usage

```bash
python3 mp3_to_m4b_covert.py
```

The script is fully interactive. It will prompt you for:

1. **MP3 folder** — path to the folder containing your MP3 files (sorted naturally by filename)
2. **Metadata** — title (required), author/artist, album, genre, year, cover art path
3. **Chapters** — auto-generated from filenames; optionally edit names manually

Output is saved as `Title.m4b` in the same directory as the input MP3s.

## Example

```
=== MP3 to M4B Audiobook Converter ===

Enter path to folder containing MP3 files: /path/to/audiobook/

Found 3 MP3 file(s) (in order):
  1. 01_Introduction.mp3
  2. 02_Chapter_One.mp3
  3. 03_Conclusion.mp3

--- Metadata ---
Title (required): My Audiobook
Author/Artist (press Enter to skip): Jane Doe
...

--- Chapters (auto-generated) ---
  1. Introduction        00:00:00
  2. Chapter One         00:12:45
  3. Conclusion          00:31:20

Would you like to manually edit the chapter names? (y/N): n

Converting 3 files into My_Audiobook.m4b...

✓ Done! Output saved to: /path/to/audiobook/My_Audiobook.m4b
```

## License

[CC BY-NC 4.0](LICENSE) — free to use and adapt for non-commercial purposes with attribution.
