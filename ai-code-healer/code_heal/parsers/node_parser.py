import re
import os
from typing import Optional, Dict, Any

class NodeErrorParser:
    """
    Parses Node.js / JavaScript tracebacks and error messages from stdout/stderr.
    """
    
    # Matches: at Object.<anonymous> (/path/to/app.js:14:5)
    # or: at /path/to/app.js:20:11
    TRACE_PATTERN = re.compile(
        r'at\s+(?:(?P<func>[^\s(]+)\s+\()?(?P<filepath>[^:\s()]+):(?P<line>\d+):(?P<col>\d+)\)?'
    )

    # Matches: ReferenceError: foo is not defined
    ERROR_PATTERN = re.compile(
        r'^(?P<error_type>[A-Za-z0-9_]*Error):\s*(?P<message>.*)$',
        re.MULTILINE
    )

    def parse(self, stderr: str, stdout: str = "", cwd: str = "") -> Optional[Dict[str, Any]]:
        combined_text = f"{stderr}\n{stdout}"
        if not combined_text.strip():
            return None

        frames = list(self.TRACE_PATTERN.finditer(combined_text))
        if not frames:
            return None

        # Take first user-space frame (ignoring internal node:internal/...)
        target_frame = None
        for f in frames:
            path = f.group("filepath")
            if "node:internal" not in path and "node_modules" not in path:
                target_frame = f
                break
        if not target_frame:
            target_frame = frames[0]

        raw_filepath = target_frame.group("filepath")
        line_num = int(target_frame.group("line"))
        func_name = target_frame.group("func") or "<anonymous>"

        filepath = raw_filepath
        if cwd and not os.path.isabs(filepath):
            candidate = os.path.join(cwd, filepath)
            if os.path.exists(candidate):
                filepath = candidate

        error_matches = list(self.ERROR_PATTERN.finditer(combined_text))
        if error_matches:
            first_err = error_matches[0]
            error_type = first_err.group("error_type")
            error_msg = first_err.group("message").strip()
        else:
            error_type = "Error"
            error_msg = "JavaScript execution error"

        return {
            "language": "javascript",
            "file_path": filepath,
            "line_number": line_num,
            "function": func_name,
            "error_type": error_type,
            "error_message": error_msg,
            "full_traceback": combined_text.strip()
        }
