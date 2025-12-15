from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

import ast
import operator
from typing import Any

SERVICE_TITLE = "Calculator MCP"
HOST = "0.0.0.0"
PORT = 3337

app = FastAPI(title=SERVICE_TITLE)


class CalculationRequest(BaseModel):
    expression: str


_ALLOWED_BIN_OPS: dict[type[ast.operator], Any] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_ALLOWED_UNARY_OPS: dict[type[ast.unaryop], Any] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_eval_expression(expression: str) -> float | int:
    """Evaluate a simple arithmetic expression using an AST whitelist."""
    tree = ast.parse(expression, mode="eval")

    def eval_node(node: ast.AST) -> float | int:
        if isinstance(node, ast.Expression):
            return eval_node(node.body)

        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY_OPS:
            operand = eval_node(node.operand)
            return _ALLOWED_UNARY_OPS[type(node.op)](operand)

        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BIN_OPS:
            left = eval_node(node.left)
            right = eval_node(node.right)
            return _ALLOWED_BIN_OPS[type(node.op)](left, right)

        raise ValueError("Unsupported expression")

    return eval_node(tree)


@app.post("/calculate")
def calculate_expression(request: CalculationRequest) -> dict[str, object]:
    try:
        result = safe_eval_expression(request.expression)
        return {"expression": request.expression, "result": result, "success": True}
    except Exception as e:
        return {"expression": request.expression, "error": str(e), "success": False}


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "Calculator", "status": "running"}


if __name__ == "__main__":
    print(f"🚀 Calculator running on http://localhost:{PORT}")
    uvicorn.run(app, host=HOST, port=PORT)