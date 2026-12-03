import re
import os
from typing import Optional, Dict, Any, List

class PythonErrorParser:
    """
    Parses Python tracebacks and error messages from stdout/stderr.
    Extracts offending file path, line number, code snippet, and error classification.
    """
    
    # Matches: File "path/to/file.py", line 42, in function_name
    TRACE_PATTERN = re.compile(
        r'File\s+["\'](?P<filepath>[^"\']+)["\'],\s+line\s+(?P<line>\d+)(?:,\s+in\s+(?P<func>[^\n]+))?'
    )

    # Matches: ZeroDivisionError: division by zero
    # or: ModuleNotFoundError: No module named 'xyz'
    ERROR_PATTERN = re.compile(
        r'^(?P<error_type>[A-Za-z0-9_]+Error|[A-Za-z0-9_]+Exception|AssertionError|SyntaxError|IndentationError):\s*(?P<message>.*)$',
        re.MULTILINE
    )

    def parse(self, stderr: str, stdout: str = "", cwd: str = "") -> Optional[Dict[str, Any]]:
        combined_text = f"{stderr}\n{stdout}"
        if not combined_text.strip():
            return None

        # Find all stack frames
        frames = list(self.TRACE_PATTERN.finditer(combined_text))
        if not frames:
            return None

        # The last frame in the traceback is usually the point of failure
        last_frame = frames[-1]
        raw_filepath = last_frame.group("filepath")
        line_num = int(last_frame.group("line"))
        func_name = last_frame.group("func") or "<module>"

        # Resolve relative to cwd if needed
        filepath = raw_filepath
        if cwd and not os.path.isabs(filepath):
            candidate = os.path.join(cwd, filepath)
            if os.path.exists(candidate):
                filepath = candidate

        # Find the error type and message
        error_matches = list(self.ERROR_PATTERN.finditer(combined_text))
        if error_matches:
            last_err = error_matches[-1]
            error_type = last_err.group("error_type")
            error_msg = last_err.group("message").strip()
        else:
            # Fallback if no specific standard exception line matched
            lines = [l.strip() for l in combined_text.splitlines() if l.strip()]
            error_type = "RuntimeError"
            error_msg = lines[-1] if lines else "Unknown runtime error"

        return {
            "language": "python",
            "file_path": filepath,
            "line_number": line_num,
            "function": func_name,
            "error_type": error_type,
            "error_message": error_msg,
            "full_traceback": combined_text.strip()
        }
