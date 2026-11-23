"""Typer command routes, Questionary choices and Rich status; operations live in model.py."""
from pathlib import Path
import subprocess
import sys
import questionary
from rich.console import Console
from rich.panel import Panel
import typer
from . import model

MENU = [
    questionary.Choice("Build and verify Peach 13", value="build"),
    questionary.Choice("Verify existing output", value="verify"),
    questionary.Choice("Exit", value="exit"),
]


def run(root, argv):
    app = typer.Typer(add_completion=False, help="Build or verify a standalone Peach 13 model. First launch: cli.py setup.")
    console = Console()
    default = root / "dist"

    def summary(result, folder, modified):
        console.print(Panel.fit("Modified model • structural checks passed" if modified else
                                "Peach 13 • both official SHA-256 digests matched"))
        for name, digest in result.items():
            console.print(f"{digest}  {folder / name}", markup=False, highlight=False)
        console.print("Open preview.html in an offline-capable browser. No server needed.")

    def operate(action, output, modified=False):
        # Relative paths always refer to project root, regardless of the launching directory.
        destination = root / output
        try:
            result = (model.build(root, destination, modified=modified) if action == "build"
                      else model.verify(destination, modified=modified))
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            console.print(f"Error: {e}", markup=False, style="red")
            raise typer.Exit(1) from e
        summary(result, destination, modified)

    @app.command()
    def build(output: Path = typer.Option(Path("dist"), help="New directory (must not exist)."),
              modified: bool = typer.Option(False, "--modified", help="Check structure, not V13 release hashes.")):
        """Build from versioned inputs and verify before creating the output directory."""
        operate("build", output, modified)

    @app.command()
    def verify(output: Path = typer.Option(Path("dist"), help="Existing build directory."),
               modified: bool = typer.Option(False, "--modified", help="Check structure, not V13 release hashes.")):
        """Verify both files, their native container, and embedded INP agreement."""
        operate("verify", output, modified)

    @app.callback(invoke_without_command=True)
    def menu(ctx: typer.Context):
        if ctx.invoked_subcommand:
            return
        if not sys.stdin.isatty():
            console.print("Use build, verify, or --help outside an interactive terminal.")
            raise typer.Exit(2)
        console.print(Panel.fit("Peach 13 • source → native INP + offline preview"))
        while True:
            action = questionary.select("Choose an operation:", choices=MENU).ask()
            if action in (None, "exit"):
                return
            answer = questionary.text("Output directory (Ctrl+C to go back):", default=str(default)).ask()
            if not answer:
                continue
            if action == "build" and not questionary.confirm(
                    f"Compile from source in scratch and create {root / answer}? Existing files will not be replaced.",
                    default=False).ask():
                continue
            try:
                operate(action, Path(answer))
            except typer.Exit:
                pass

    app(args=argv, prog_name="cli.py")
    return 0
