import os
import subprocess
import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from typing import Optional
from pathlib import Path

app = typer.Typer(
    help="Join numerically ordered MP4 videos into a single file.",
    add_completion=False,
)
console = Console()

def check_ffmpeg():
    """Verify that ffmpeg is installed and accessible."""
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        console.print("[red]Error: ffmpeg is not installed or not found in PATH.[/red]")
        raise typer.Exit(code=1)

@app.command()
def main(
    directory: Optional[Path] = typer.Argument(
        None, help="Directory containing the video clips. Defaults to current directory."
    ),
    output: str = typer.Option(
        "video_output.mp4", "--output", "-o", help="Name of the output video file."
    ),
    force: bool = typer.Option(
        False, "--force", "-f", help="Overwrite existing output file without asking."
    ),
):
    """
    Joins MP4 files named 1.mp4, 2.mp4, etc., in numerical order.
    """
    if directory is None:
        directory = Path.cwd()
    
    if not directory.is_dir():
        console.print(f"[red]Error: {directory} is not a valid directory.[/red]")
        raise typer.Exit(code=1)

    # Check for ffmpeg
    check_ffmpeg()

    # Discover and sort files
    clips = []
    for file in directory.glob("*.mp4"):
        stem = file.stem
        if stem.isdigit():
            clips.append((int(stem), file))
    
    # Sort clips numerically
    clips.sort(key=lambda x: x[0])
    
    if len(clips) < 2:
        console.print(Panel(
            "[yellow]Validation Failed:[/yellow]\n"
            "Need at least [bold]two[/bold] numerically named MP4 files (e.g., 1.mp4, 2.mp4).\n"
            f"Found: {len(clips)} clip(s).",
            title="[bold red]Error[/bold red]",
            border_style="red"
        ))
        raise typer.Exit(code=1)

    # Check if output file already exists
    output_path = directory / output
    if output_path.exists() and not force:
        confirm = typer.confirm(f"File '{output}' already exists. Overwrite?")
        if not confirm:
            console.print("[yellow]Aborted.[/yellow]")
            raise typer.Exit()

    # Generate concat list
    concat_list_path = directory / "temp_concat_list.txt"
    try:
        with open(concat_list_path, "w") as f:
            for _, clip_path in clips:
                # Use absolute paths for FFmpeg to be safe
                f.write(f"file '{clip_path.resolve()}'\n")

        console.print(f"[green]Found {len(clips)} clips to join.[/green]")
        
        # Execute FFmpeg
        cmd = [
            "ffmpeg",
            "-y" if force or output_path.exists() else "-n", # -n is redundant because of our check but safe
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list_path),
            "-c", "copy",
            str(output_path)
        ]

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Stitching videos...", total=None)
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                console.print(f"[red]FFmpeg Error:[/red]\n{result.stderr}")
                raise typer.Exit(code=1)

        console.print(Panel(
            f"[bold green]Success![/bold green]\n"
            f"Videos joined successfully into: [cyan]{output_path.name}[/cyan]\n"
            f"Total segments: {len(clips)}",
            border_style="green"
        ))

    except Exception as e:
        console.print(f"[red]An unexpected error occurred: {e}[/red]")
        raise typer.Exit(code=1)
    finally:
        # Cleanup
        if concat_list_path.exists():
            concat_list_path.unlink()

if __name__ == "__main__":
    app()
