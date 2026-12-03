import click
import os
import sys

from code_heal.orchestrator import AutoHealOrchestrator

@click.group()
@click.version_option(version="1.0.0")
def main():
    """
    AI Code Healer - Autonomous Code Repair & Debugging CLI.
    Automatically detects project runtime errors, patches the code, and verifies the fix.
    """
    pass

@main.command(name="run")
@click.argument("cmd", nargs=-1, required=True)
@click.option("--auto/--interactive", default=True, help="Automatically apply patches without prompting.")
@click.option("--attempts", "-n", default=3, type=int, help="Maximum self-healing attempts.")
@click.option("--cwd", "-d", default=None, type=click.Path(exists=True, file_okay=False), help="Project working directory.")
def run_command(cmd, auto, attempts, cwd):
    """
    Execute a project command and auto-heal any code errors.
    
    Example:
        code-heal run python app.py
        code-heal run npm test
        code-heal run pytest tests/
    """
    full_cmd = " ".join(cmd)
    target_dir = cwd or os.getcwd()

    orchestrator = AutoHealOrchestrator(
        cwd=target_dir,
        max_attempts=attempts,
        auto_apply=auto
    )
    success = orchestrator.run_and_heal(full_cmd)
    if not success:
        sys.exit(1)

if __name__ == "__main__":
    main()
