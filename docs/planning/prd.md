# Product Requirements Document: Video Stitcher CLI

## Vision
A global, lightweight CLI tool to automate the concatenation of numerically ordered video clips, saving time for creators who handle multi-part recordings.

## Target Audience
Creators and developers working in environments with segmented video outputs (e.g., from encoders or mobile apps).

## Requirements
- **Input**: Directory path containing files named `1.mp4`, `2.mp4`, etc.
- **Output**: A single `video_output.mp4` (or custom name) containing all clips in order.
- **Minimum Clips**: 2.
- **Maximum Clips**: Limited only by system time/storage.
- **Performance**: Must use stream copying (no re-encoding) by default to ensure high speed and zero quality loss.
- **Environment**: Global availability on Linux/WSL.

## Acceptance Criteria
1. Tool can be called from any directory via `video-stitcher`.
2. Validates existence of at least two segments.
3. Errors are handled gracefully with descriptive messages.
4. Temporary files are cleaned up after execution.
