# Architecture Decisions: Video Stitcher CLI

## Tech Stack
- **Language**: Python 3.12+
- **CLI Framework**: `typer and rich` (for robust argument parsing and help menus).
- **Core Engine**: `ffmpeg` (via subprocess for zero-overhead stream copying).
- **Package Manager**: `uv` (for modern, fast dependency management).

## Component Breakdown
1. **File Resolver**: Scans the filesystem, identifies `N.mp4` pattern, and sorts numerically.
2. **Task Validator**: Ensures minimum count and file integrity.
3. **FFmpeg Wrapper**: Generates the `concat` instruction file and manages the subprocess.
4. **Cleanup Handler**: Ensures idempotent execution by removing temp files.

## Workflow
1. User runs `video-stitcher [DIR]`.
2. App validates `ffmpeg` presence.
3. App generates `segments.txt`.
4. App executes concatenation.
5. App verifies output and cleans up.
