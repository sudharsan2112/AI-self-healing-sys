from code_heal.engine.heuristics import HeuristicFixEngine
from code_heal.engine.llm_fixer import LLMFixEngine
from code_heal.engine.patcher import FilePatcher
from typing import Optional, Dict, Any

class CompositeFixEngine:
    def __init__(self):
        self.llm_engine = LLMFixEngine()
        self.heuristic_engine = HeuristicFixEngine()
        self.patcher = FilePatcher()

    def generate_fix(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        # First try LLM if an API key is available
        if self.llm_engine.is_available():
            fix = self.llm_engine.generate_fix(error_info, context)
            if fix:
                return fix

        # Fallback to local heuristic & AST engine (works 100% offline)
        return self.heuristic_engine.generate_fix(error_info, context)
