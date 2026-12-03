import os
from typing import Dict, Any, Optional, List

class CodeContextHarvester:
    def harvest(self, file_path: str, line_number: int, window: int = 20) -> Optional[Dict[str, Any]]:
        if not os.path.exists(file_path):
            return None

        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()

            total_lines = len(lines)
            target_idx = line_number - 1  # 0-indexed

            start_idx = max(0, target_idx - window)
            end_idx = min(total_lines, target_idx + window + 1)

            context_lines = []
            for i in range(start_idx, end_idx):
                line_content = lines[i].rstrip("\r\n")
                prefix = ">> " if i == target_idx else "   "
                context_lines.append(f"{prefix}{i + 1:4d} | {line_content}")

            snippet = "\n".join(context_lines)
            offending_line = lines[target_idx].rstrip("\r\n") if 0 <= target_idx < total_lines else ""

            return {
                "file_path": file_path,
                "line_number": line_number,
                "total_lines": total_lines,
                "offending_line": offending_line,
                "snippet": snippet,
                "full_code": "".join(lines)
            }
        except Exception as e:
            return None
