import re
import difflib
from typing import Optional, Dict, Any, List

COMMON_STDLIB_MODULES = {
    "json", "os", "sys", "time", "math", "random", "re", "datetime",
    "collections", "itertools", "functools", "pathlib", "shutil", "urllib",
    "uuid", "hashlib", "copy", "subprocess", "logging", "typing"
}

class HeuristicFixEngine:
    """
    Offline Rule & AST based code repair engine.
    Fixes common syntax errors, missing imports, zero-division, typos, and guards without needing an LLM API key.
    """

    def generate_fix(self, error_info: Dict[str, Any], context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        err_type = error_info.get("error_type", "")
        err_msg = error_info.get("error_message", "")
        line_num = error_info.get("line_number", 1)
        full_code = context.get("full_code", "")
        lines = full_code.splitlines(keepends=True)

        if not lines or line_num > len(lines):
            return None

        target_idx = line_num - 1
        curr_line = lines[target_idx]

        fixed_lines = list(lines)
        explanation = ""

        # 1. ModuleNotFoundError / ImportError
        if err_type in ["ModuleNotFoundError", "ImportError"]:
            match = re.search(r"No module named ['\"]([^'\"]+)['\"]", err_msg)
            if match:
                mod_name = match.group(1).split(".")[0]
                if mod_name in COMMON_STDLIB_MODULES:
                    fixed_lines.insert(0, f"import {mod_name}\n")
                    explanation = f"Added missing standard library import: 'import {mod_name}'"
                else:
                    return None

        # 2. NameError: name 'x' is not defined
        elif err_type == "NameError":
            match = re.search(r"name ['\"]([^'\"]+)['\"] is not defined", err_msg)
            if match:
                missing_name = match.group(1)
                
                # Check if it's a standard module used without import
                if missing_name in COMMON_STDLIB_MODULES:
                    fixed_lines.insert(0, f"import {missing_name}\n")
                    explanation = f"Auto-imported standard library module '{missing_name}'"
                else:
                    # Check for typo against existing variable/function names in the file
                    tokens = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", full_code))
                    tokens.discard(missing_name)
                    close_matches = difflib.get_close_matches(missing_name, tokens, n=1, cutoff=0.7)
                    if close_matches:
                        corrected_name = close_matches[0]
                        # Replace in curr_line
                        new_line = re.sub(r"\b" + re.escape(missing_name) + r"\b", corrected_name, curr_line)
                        if new_line != curr_line:
                            fixed_lines[target_idx] = new_line
                            explanation = f"Corrected typo '{missing_name}' -> '{corrected_name}'"

        # 3. ZeroDivisionError: division by zero
        elif err_type == "ZeroDivisionError":
            # Match: x / y -> (x / y) if y != 0 else 0
            div_match = re.search(r"([A-Za-z0-9_().]+)\s*/\s*([A-Za-z0-9_().]+)", curr_line)
            if div_match:
                numerator = div_match.group(1)
                denominator = div_match.group(2)
                replacement = f"({numerator} / {denominator} if {denominator} != 0 else 0)"
                fixed_lines[target_idx] = curr_line.replace(f"{numerator} / {denominator}", replacement)
                explanation = f"Added zero-division safety guard on denominator '{denominator}'"

        # 4. SyntaxError: expected ':'
        elif err_type == "SyntaxError":
            stripped = curr_line.rstrip()
            if any(stripped.startswith(k) for k in ["if ", "elif ", "else", "for ", "while ", "def ", "class ", "try", "except"]):
                if not stripped.endswith(":"):
                    fixed_lines[target_idx] = stripped + ":\n"
                    explanation = "Appended missing colon ':' to compound statement"

        # 5. KeyError: 'xyz'
        elif err_type == "KeyError":
            # Match: d['key'] -> d.get('key', None)
            key_match = re.search(r"([A-Za-z0-9_]+)\[(['\"][^'\"]+['\"])\]", curr_line)
            if key_match:
                d_name = key_match.group(1)
                k_val = key_match.group(2)
                fixed_lines[target_idx] = curr_line.replace(f"{d_name}[{k_val}]", f"{d_name}.get({k_val}, None)")
                explanation = f"Replaced direct key indexing with safe dictionary lookup: {d_name}.get({k_val}, None)"

        # 6. IndexError: list index out of range
        elif err_type == "IndexError":
            idx_match = re.search(r"([A-Za-z0-9_]+)\[([A-Za-z0-9_]+)\]", curr_line)
            if idx_match:
                arr = idx_match.group(1)
                idx = idx_match.group(2)
                replacement = f"({arr}[{idx}] if len({arr}) > {idx} else None)"
                fixed_lines[target_idx] = curr_line.replace(f"{arr}[{idx}]", replacement)
                explanation = f"Added safe list bounds check: len({arr}) > {idx}"

        # 7. TypeError: unsupported operand type(s) for +: 'int' and 'str'
        elif err_type == "TypeError" and "can only concatenate" in err_msg or "unsupported operand type" in err_msg:
            # Check for str + int or int + str
            concat_match = re.search(r"(['\"][^'\"]*['\"])\s*\+\s*([A-Za-z0-9_]+)", curr_line)
            if concat_match:
                str_part = concat_match.group(1)
                var_part = concat_match.group(2)
                fixed_lines[target_idx] = curr_line.replace(f"{str_part} + {var_part}", f"{str_part} + str({var_part})")
                explanation = f"Wrapped variable '{var_part}' with str() to fix concatenation type mismatch"

        if not explanation or fixed_lines == lines:
            return None

        return {
            "fixed_code": "".join(fixed_lines),
            "explanation": explanation,
            "engine": "HeuristicFixEngine"
        }
