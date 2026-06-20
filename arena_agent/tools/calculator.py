import ast
import operator
import logging

logger = logging.getLogger("arena_agent.tools.calculator")

# Supported operators
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}

def evaluate_expression(expr: str) -> str:
    """
    Safely evaluates simple mathematical expressions.
    """
    logger.info(f"[Calculator] Evaluating expression: {expr}")
    try:
        node = ast.parse(expr, mode='eval')
        
        def _eval(node):
            if isinstance(node, ast.Expression):
                return _eval(node.body)
            elif isinstance(node, ast.Num):  # python < 3.8
                return node.n
            elif isinstance(node, ast.Constant):  # python >= 3.8
                if isinstance(node.value, (int, float)):
                    return node.value
                raise TypeError(f"Unsupported constant type: {type(node.value)}")
            elif isinstance(node, ast.BinOp):
                left = _eval(node.left)
                right = _eval(node.right)
                op_type = type(node.op)
                if op_type in OPERATORS:
                    return OPERATORS[op_type](left, right)
                raise TypeError(f"Unsupported binary operator: {op_type}")
            elif isinstance(node, ast.UnaryOp):
                operand = _eval(node.operand)
                op_type = type(node.op)
                if op_type in OPERATORS:
                    return OPERATORS[op_type](operand)
                raise TypeError(f"Unsupported unary operator: {op_type}")
            else:
                raise TypeError(f"Unsupported syntax: {type(node)}")

        result = _eval(node)
        return str(result)
    except Exception as e:
        logger.error(f"[Calculator] Failed to evaluate: {e}")
        return f"Error: Cannot evaluate expression safely. Reason: {e}"
