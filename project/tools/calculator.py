"""
tools/calculator.py - Safe Calculator Tool
Evaluates mathematical expressions safely (no eval on arbitrary code).
"""

from __future__ import annotations
import re
import math
import ast
import operator


# Allowed operators mapping
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

SAFE_FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "ceil": math.ceil,
    "floor": math.floor,
    "log": math.log,
    "log10": math.log10,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "pi": math.pi,
    "e": math.e,
    "round": round,
    "pow": math.pow,
}


def _safe_eval(node):
    """Recursively evaluate an AST node with only safe operations."""
    if isinstance(node, ast.Num):  # Python 3.7 compatibility
        return node.n
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"Unsupported constant: {node.value}")
    elif isinstance(node, ast.BinOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError(f"Unsupported operator: {node.op}")
        return op(_safe_eval(node.left), _safe_eval(node.right))
    elif isinstance(node, ast.UnaryOp):
        op = OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError(f"Unsupported unary operator: {node.op}")
        return op(_safe_eval(node.operand))
    elif isinstance(node, ast.Call):
        fn_name = node.func.id if isinstance(node.func, ast.Name) else None
        if fn_name not in SAFE_FUNCTIONS:
            raise ValueError(f"Function '{fn_name}' is not allowed.")
        args = [_safe_eval(a) for a in node.args]
        return SAFE_FUNCTIONS[fn_name](*args)
    elif isinstance(node, ast.Name):
        if node.id in SAFE_FUNCTIONS:
            return SAFE_FUNCTIONS[node.id]
        raise ValueError(f"Unknown name: {node.id}")
    else:
        raise ValueError(f"Unsupported AST node: {type(node)}")


class CalculatorTool:
    """
    Safely evaluates mathematical expressions from strings.
    Supports: +, -, *, /, **, %, sqrt, sin, cos, log, pi, e, etc.
    """

    def calculate(self, expression: str) -> str:
        """
        Evaluate expression and return result as a string.
        Returns an error message if evaluation fails.
        """
        try:
            # Clean up the expression
            expr = expression.strip()
            expr = expr.replace("^", "**")   # support ^ as power
            expr = re.sub(r'[^\d\s\+\-\*\/\(\)\.\%a-zA-Z_,]', '', expr)

            tree = ast.parse(expr, mode='eval')
            result = _safe_eval(tree.body)

            # Format output
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            return str(result)

        except ZeroDivisionError:
            return "Error: Division by zero."
        except Exception as e:
            return f"Error: {e}"

    def extract_and_calculate(self, text: str) -> str:
        """
        Extract a math expression from natural language text and evaluate it.
        e.g. "What is 25 * 4 + 10?" → "110"
        """
        # Patterns like "25 * 4", "3 + 5", "sqrt(16)" etc.
        pattern = r'[\d\s\+\-\*\/\^\(\)\.%a-zA-Z_,]+'
        matches = re.findall(pattern, text)
        for m in matches:
            m = m.strip()
            if re.search(r'\d', m):   # must contain at least one digit
                result = self.calculate(m)
                if not result.startswith("Error"):
                    return f"{m.strip()} = {result}"
        return "Could not find a valid mathematical expression."


# ──────────────────────────────────────────────
if __name__ == "__main__":
    calc = CalculatorTool()
    tests = ["2 + 2", "sqrt(144)", "3 ** 4", "100 / 5", "(3 + 7) * 4"]
    for t in tests:
        print(f"{t} = {calc.calculate(t)}")
