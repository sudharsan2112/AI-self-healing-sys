import os
import re
import json
from typing import Optional, Dict, Any

class LLMFixEngine:
    """
    LLM-powered code repair engine. Supports Google Gemini, OpenAI, Anthropic, and local Ollama.
    """

    def __init__(self):
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")

    def is_available(self) -> bool:
        return bool(self.gemini_key or self.openai_key or self.anthropic_key)

    def generate_fix(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not self.is_available():
            return None

        prompt = f"""You are an autonomous AI code healer. Fix the error in the following code.
Return ONLY the full corrected code within a single ```python or ```javascript markdown block, followed by a brief 1-line explanation starting with 'EXPLANATION: '.

ERROR INFO:
Type: {error_info.get('error_type')}
Message: {error_info.get('error_message')}
Failing File: {error_info.get('file_path')}
Failing Line: {error_info.get('line_number')}

FULL SOURCE CODE:
{context.get('full_code')}
"""
        try:
            # If Gemini is configured
            if self.gemini_key:
                import google.generativeai as genai
                genai.configure(api_key=self.gemini_key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(prompt)
                return self._parse_llm_response(response.text)

            # If OpenAI is configured
            if self.openai_key:
                from openai import OpenAI
                client = OpenAI(api_key=self.openai_key)
                res = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1
                )
                return self._parse_llm_response(res.choices[0].message.content)

        except Exception as e:
            return None

        return None

    def _parse_llm_response(self, text: str) -> Optional[Dict[str, Any]]:
        code_match = re.search(r"```(?:[a-zA-Z0-9_-]+)?\n(.*?)```", text, re.DOTALL)
        if not code_match:
            return None

        fixed_code = code_match.group(1)
        expl_match = re.search(r"EXPLANATION:\s*(.*)", text)
        explanation = expl_match.group(1).strip() if expl_match else "AI-generated code fix applied"

        return {
            "fixed_code": fixed_code,
            "explanation": explanation,
            "engine": "LLMFixEngine"
        }
