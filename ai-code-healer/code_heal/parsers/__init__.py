from code_heal.parsers.python_parser import PythonErrorParser
from code_heal.parsers.node_parser import NodeErrorParser
from typing import Optional, Dict, Any

class UniversalErrorParser:
    def __init__(self):
        self.parsers = [
            PythonErrorParser(),
            NodeErrorParser()
        ]

    def parse(self, stderr: str, stdout: str = "", cwd: str = "") -> Optional[Dict[str, Any]]:
        for parser in self.parsers:
            res = parser.parse(stderr, stdout, cwd)
            if res:
                return res
        return None
