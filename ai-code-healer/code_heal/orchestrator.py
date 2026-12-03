import os
import json
import time
from typing import Dict, Any, Optional, List
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from code_heal.runner import CommandRunner
from code_heal.parsers import UniversalErrorParser
from code_heal.context import CodeContextHarvester
from code_heal.engine import CompositeFixEngine
from code_heal.engine.patcher import FilePatcher

console = Console(force_terminal=True, legacy_windows=False)

HISTORY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web", "history.json")

class AutoHealOrchestrator:
    def __init__(self, cwd: str = None, max_attempts: int = 5, auto_apply: bool = True):
        self.cwd = cwd or os.getcwd()
        self.max_attempts = max_attempts
        self.auto_apply = auto_apply
        self.runner = CommandRunner(cwd=self.cwd)
        self.parser = UniversalErrorParser()
        self.harvester = CodeContextHarvester()
        self.engine = CompositeFixEngine()
        self.patcher = FilePatcher()

    def run_and_heal(self, command: str) -> bool:
        res = self.heal_detailed(command)
        return res["success"]

    def heal_detailed(self, command: str) -> Dict[str, Any]:
        start_time = time.time()
        console.print(Panel(
            f"[bold cyan]AI Code Healer[/bold cyan] v1.0.0\n"
            f"[dim]Working Directory:[/dim] {self.cwd}\n"
            f"[dim]Executing Target Command:[/dim] [yellow]{command}[/yellow]",
            border_style="cyan"
        ))

        patched_files = set()
        initial_file_states = {}
        attempt_records = []

        for attempt in range(1, self.max_attempts + 1):
            console.print(f"\n[bold blue]=== Attempt {attempt}/{self.max_attempts}: Running Command ===[/bold blue]")
            exec_res = self.runner.run(command)

            # If command succeeded
            if exec_res["success"]:
                duration = round(time.time() - start_time, 2)
                console.print(f"[bold green][PASS] Command executed successfully![/bold green] (Exit Code: 0, Time: {duration}s)")
                if exec_res["stdout"].strip():
                    console.print(Panel(exec_res["stdout"].strip(), title="[green]Command Output[/green]", border_style="green"))

                for pf in patched_files:
                    self.patcher.cleanup_backup(pf)

                console.print(f"\n[bold green]PROJECT SUCCESSFULLY HEALED![/bold green]")
                
                result_data = {
                    "command": command,
                    "success": True,
                    "duration_seconds": duration,
                    "attempts": attempt_records,
                    "output": exec_res["stdout"].strip(),
                    "files_modified": [os.path.basename(f) for f in patched_files]
                }
                self._save_history(result_data)
                return result_data

            # Command failed - parse error
            console.print(f"[bold red][FAIL] Command Failed![/bold red] (Exit Code: {exec_res['exit_code']})")
            error_info = self.parser.parse(exec_res["stderr"], exec_res["stdout"], cwd=self.cwd)

            if not error_info:
                console.print("[yellow]Could not pinpoint exact file/line from stack trace. Raw error output:[/yellow]")
                console.print(exec_res["stderr"] or exec_res["stdout"])
                self._rollback_all(patched_files)
                return {
                    "command": command,
                    "success": False,
                    "duration_seconds": round(time.time() - start_time, 2),
                    "attempts": attempt_records,
                    "error": "Could not parse file from stack trace",
                    "output": exec_res["stderr"] or exec_res["stdout"],
                    "files_modified": []
                }

            # Display error card
            console.print(Panel(
                f"[bold red]{error_info['error_type']}:[/bold red] {error_info['error_message']}\n"
                f"[dim]File:[/dim] [cyan]{error_info['file_path']}[/cyan]:[yellow]{error_info['line_number']}[/yellow]\n"
                f"[dim]Scope:[/dim] {error_info['function']}()",
                title="[red]Error Detected[/red]",
                border_style="red"
            ))

            # Record initial pristine state of file for before-and-after comparison
            file_to_patch = error_info["file_path"]
            if file_to_patch not in initial_file_states and os.path.exists(file_to_patch):
                with open(file_to_patch, "r", encoding="utf-8", errors="replace") as f:
                    initial_file_states[file_to_patch] = f.read()

            # Harvest context around error line
            context = self.harvester.harvest(file_to_patch, error_info["line_number"])
            if not context:
                console.print(f"[red]Could not open source file: {file_to_patch}[/red]")
                self._rollback_all(patched_files)
                return {
                    "command": command,
                    "success": False,
                    "duration_seconds": round(time.time() - start_time, 2),
                    "attempts": attempt_records,
                    "error": f"Could not open source file: {file_to_patch}",
                    "output": exec_res["stderr"],
                    "files_modified": []
                }

            console.print("[dim]Generating targeted AI code fix...[/dim]")
            fix_result = self.engine.generate_fix(error_info, context)

            if not fix_result:
                console.print("[yellow]No automated fix candidate found for this error.[/yellow]")
                self._rollback_all(patched_files)
                return {
                    "command": command,
                    "success": False,
                    "duration_seconds": round(time.time() - start_time, 2),
                    "attempts": attempt_records,
                    "error": "No automated fix candidate found",
                    "output": exec_res["stderr"],
                    "files_modified": []
                }

            # Display diff
            diff_text = self.patcher.get_diff(file_to_patch, fix_result["fixed_code"])
            console.print(Panel(
                Syntax(diff_text or "No diff", "diff", theme="monokai"),
                title=f"[cyan]Proposed Fix ({fix_result['engine']})[/cyan] - {fix_result['explanation']}",
                border_style="cyan"
            ))

            # Record attempt metadata
            before_code = context["full_code"]
            after_code = fix_result["fixed_code"]
            attempt_records.append({
                "attempt": attempt,
                "error_type": error_info["error_type"],
                "error_message": error_info["error_message"],
                "file_path": file_to_patch,
                "file_name": os.path.basename(file_to_patch),
                "line_number": error_info["line_number"],
                "explanation": fix_result["explanation"],
                "diff": diff_text,
                "before_code": before_code,
                "after_code": after_code
            })

            # Apply patch
            if not self.auto_apply:
                confirm = console.input("[bold yellow]Apply this patch to the file? [Y/n]: [/bold yellow]").strip().lower()
                if confirm in ["n", "no"]:
                    console.print("[yellow]Fix cancelled by user.[/yellow]")
                    self._rollback_all(patched_files)
                    return {
                        "command": command,
                        "success": False,
                        "duration_seconds": round(time.time() - start_time, 2),
                        "attempts": attempt_records,
                        "error": "Cancelled by user",
                        "output": "User declined patch",
                        "files_modified": []
                    }

            success = self.patcher.apply_patch(file_to_patch, fix_result["fixed_code"])
            if success:
                patched_files.add(file_to_patch)
                console.print(f"[green][OK] Applied patch to {os.path.basename(file_to_patch)}. Re-testing...[/green]")
            else:
                console.print(f"[red][ERR] Failed to write patch to {file_to_patch}[/red]")
                self._rollback_all(patched_files)
                return {
                    "command": command,
                    "success": False,
                    "duration_seconds": round(time.time() - start_time, 2),
                    "attempts": attempt_records,
                    "error": f"Failed writing to {file_to_patch}",
                    "output": "Write permission error",
                    "files_modified": []
                }

        # Final verification check after all patches applied
        console.print(f"\n[bold blue]=== Final Verification Run ===[/bold blue]")
        final_res = self.runner.run(command)
        duration = round(time.time() - start_time, 2)
        if final_res["success"]:
            console.print(f"[bold green][PASS] Command executed successfully![/bold green] (Exit Code: 0, Time: {duration}s)")
            if final_res["stdout"].strip():
                console.print(Panel(final_res["stdout"].strip(), title="[green]Command Output[/green]", border_style="green"))

            for pf in patched_files:
                self.patcher.cleanup_backup(pf)

            console.print(f"\n[bold green]PROJECT SUCCESSFULLY HEALED![/bold green]")
            result_data = {
                "command": command,
                "success": True,
                "duration_seconds": duration,
                "attempts": attempt_records,
                "output": final_res["stdout"].strip(),
                "files_modified": [os.path.basename(f) for f in patched_files],
                "initial_code": list(initial_file_states.values())[0] if initial_file_states else "",
                "final_code": after_code if attempt_records else ""
            }
            self._save_history(result_data)
            return result_data

        # If still failing after max attempts
        console.print(f"[bold red][ERR] Max attempts reached ({self.max_attempts}). Rolling back modified files to safe state.[/bold red]")
        self._rollback_all(patched_files)
        return {
            "command": command,
            "success": False,
            "duration_seconds": duration,
            "attempts": attempt_records,
            "error": "Max attempts reached without successful pass",
            "output": final_res["stderr"] or final_res["stdout"],
            "files_modified": []
        }

    def _rollback_all(self, patched_files):
        for pf in list(patched_files):
            self.patcher.rollback(pf)
            console.print(f"[yellow]Restored original {os.path.basename(pf)}[/yellow]")
        patched_files.clear()

    def _save_history(self, result_data: Dict[str, Any]):
        try:
            os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
            history = []
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    history = json.load(f)
            history.insert(0, {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                **result_data
            })
            # Keep top 30
            history = history[:30]
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2)
        except Exception:
            pass
