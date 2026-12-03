import subprocess
import time
import os
from typing import Tuple, Dict, Any

class CommandRunner:
    def __init__(self, cwd: str = None):
        self.cwd = cwd or os.getcwd()

    def run(self, command: str, timeout: int = 60) -> Dict[str, Any]:
        """
        Executes a shell command and captures stdout, stderr, exit code, and duration.
        """
        start_time = time.time()
        try:
            # Use shell execution appropriate for the host OS
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=self.cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace"
            )
            stdout, stderr = process.communicate(timeout=timeout)
            duration = round(time.time() - start_time, 2)
            
            return {
                "command": command,
                "exit_code": process.returncode,
                "success": process.returncode == 0,
                "stdout": stdout,
                "stderr": stderr,
                "duration_seconds": duration,
                "timed_out": False
            }
        except subprocess.TimeoutExpired:
            process.kill()
            return {
                "command": command,
                "exit_code": -1,
                "success": False,
                "stdout": "",
                "stderr": f"Command timed out after {timeout} seconds.",
                "duration_seconds": timeout,
                "timed_out": True
            }
        except Exception as e:
            return {
                "command": command,
                "exit_code": 1,
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "duration_seconds": round(time.time() - start_time, 2),
                "timed_out": False
            }
