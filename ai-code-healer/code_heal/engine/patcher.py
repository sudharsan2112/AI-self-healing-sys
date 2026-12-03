import os
import shutil
import difflib
from typing import Optional, List

class FilePatcher:
    def __init__(self):
        self.backups = {}

    def backup(self, file_path: str) -> str:
        backup_path = f"{file_path}.codeheal.bak"
        shutil.copy2(file_path, backup_path)
        self.backups[file_path] = backup_path
        return backup_path

    def get_diff(self, file_path: str, new_content: str) -> str:
        if not os.path.exists(file_path):
            return ""

        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            old_content = f.read()

        old_lines = old_content.splitlines(keepends=True)
        new_lines = new_content.splitlines(keepends=True)

        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{os.path.basename(file_path)}",
            tofile=f"b/{os.path.basename(file_path)}",
            lineterm=""
        )
        return "".join(diff)

    def apply_patch(self, file_path: str, new_content: str) -> bool:
        try:
            self.backup(file_path)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(new_content)
            return True
        except Exception:
            return False

    def rollback(self, file_path: str) -> bool:
        backup_path = self.backups.get(file_path)
        if backup_path and os.path.exists(backup_path):
            shutil.copy2(backup_path, file_path)
            os.remove(backup_path)
            del self.backups[file_path]
            return True
        return False

    def cleanup_backup(self, file_path: str):
        backup_path = self.backups.get(file_path)
        if backup_path and os.path.exists(backup_path):
            os.remove(backup_path)
            del self.backups[file_path]
