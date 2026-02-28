import re
import json
import ast
import operator
from typing import Any, Dict, Optional
from datetime import datetime


SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.And: lambda a, b: a and b,
    ast.Or: lambda a, b: a or b,
    ast.Not: operator.not_,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

SAFE_FUNCTIONS = {
    'int': int,
    'float': float,
    'str': str,
    'len': len,
    'abs': abs,
    'min': min,
    'max': max,
    'sum': sum,
    'round': round,
    'list': list,
    'dict': dict,
    'tuple': tuple,
    'bool': bool,
    'range': range,
    'enumerate': enumerate,
    'zip': zip,
    'sorted': sorted,
    'reversed': reversed,
    'type': type,
    'isinstance': isinstance,
}


class SafeEval:
    def __init__(self, variables: Dict[str, Any] = None):
        self.variables = variables or {}
    
    def eval(self, expr: str) -> Any:
        try:
            tree = ast.parse(expr, mode='eval')
            return self._eval_node(tree.body)
        except Exception:
            return expr
    
    def _eval_node(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        
        elif isinstance(node, ast.Name):
            if node.id in self.variables:
                return self.variables[node.id]
            if node.id in SAFE_FUNCTIONS:
                return SAFE_FUNCTIONS[node.id]
            return node.id
        
        elif isinstance(node, ast.BinOp):
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            op_type = type(node.op)
            if op_type in SAFE_OPERATORS:
                return SAFE_OPERATORS[op_type](left, right)
            raise ValueError(f"不支持的操作符: {op_type}")
        
        elif isinstance(node, ast.Compare):
            left = self._eval_node(node.left)
            for op, comparator in zip(node.ops, node.comparators):
                right = self._eval_node(comparator)
                op_type = type(op)
                if op_type in SAFE_OPERATORS:
                    if not SAFE_OPERATORS[op_type](left, right):
                        return False
                left = right
            return True
        
        elif isinstance(node, ast.BoolOp):
            values = [self._eval_node(v) for v in node.values]
            if isinstance(node.op, ast.And):
                return all(values)
            elif isinstance(node.op, ast.Or):
                return any(values)
        
        elif isinstance(node, ast.UnaryOp):
            operand = self._eval_node(node.operand)
            op_type = type(node.op)
            if op_type in SAFE_OPERATORS:
                return SAFE_OPERATORS[op_type](operand)
        
        elif isinstance(node, ast.Call):
            func = self._eval_node(node.func)
            args = [self._eval_node(arg) for arg in node.args]
            kwargs = {kw.arg: self._eval_node(kw.value) for kw in node.keywords}
            return func(*args, **kwargs)
        
        elif isinstance(node, ast.Attribute):
            obj = self._eval_node(node.value)
            if isinstance(obj, dict):
                return obj.get(node.attr)
            return getattr(obj, node.attr, None)
        
        elif isinstance(node, ast.Subscript):
            obj = self._eval_node(node.value)
            index = self._eval_node(node.slice)
            return obj[index]
        
        elif isinstance(node, ast.List):
            return [self._eval_node(item) for item in node.elts]
        
        elif isinstance(node, ast.Tuple):
            return tuple(self._eval_node(item) for item in node.elts)
        
        elif isinstance(node, ast.Dict):
            keys = [self._eval_node(k) if k else None for k in node.keys]
            values = [self._eval_node(v) for v in node.values]
            return dict(zip(keys, values))
        
        elif isinstance(node, ast.IfExp):
            test = self._eval_node(node.test)
            if test:
                return self._eval_node(node.body)
            return self._eval_node(node.orelse)
        
        elif isinstance(node, ast.Slice):
            lower = self._eval_node(node.lower) if node.lower else None
            upper = self._eval_node(node.upper) if node.upper else None
            step = self._eval_node(node.step) if node.step else None
            return slice(lower, upper, step)
        
        elif hasattr(ast, 'Index') and isinstance(node, ast.Index):
            return self._eval_node(node.value)
        
        raise ValueError(f"不支持的节点类型: {type(node)}")


class ContextManager:
    def __init__(self):
        self._variables: Dict[str, Any] = {}
        self._history: list = []
        self._max_history = 100

    def get(self, key: str, default: Any = None) -> Any:
        return self._variables.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._variables[key] = value
        self._add_history(f"SET {key} = {repr(value)[:100]}")

    def delete(self, key: str) -> bool:
        if key in self._variables:
            del self._variables[key]
            self._add_history(f"DELETE {key}")
            return True
        return False

    def clear(self) -> None:
        self._variables.clear()
        self._add_history("CLEAR ALL")

    def get_all(self) -> Dict[str, Any]:
        return self._variables.copy()

    def set_all(self, variables: Dict[str, Any]) -> None:
        self._variables.update(variables)

    def resolve_value(self, value: Any) -> Any:
        if isinstance(value, str):
            return self._resolve_string(value)
        elif isinstance(value, dict):
            return {k: self.resolve_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [self.resolve_value(item) for item in value]
        return value

    def _resolve_string(self, text: str) -> str:
        pattern = r'\{\{([^}]+)\}\}'
        
        def replace_var(match):
            expr = match.group(1).strip()
            return str(self._evaluate_expression(expr))
        
        return re.sub(pattern, replace_var, text)

    def _evaluate_expression(self, expr: str) -> Any:
        expr = expr.strip()
        
        if expr in self._variables:
            return self._variables[expr]
        
        if '.' in expr and not any(c in expr for c in ['(', '+', '-', '*', '/', '<', '>', '=']):
            parts = expr.split('.')
            obj = self._variables.get(parts[0])
            for part in parts[1:]:
                if isinstance(obj, dict):
                    obj = obj.get(part)
                elif hasattr(obj, part):
                    obj = getattr(obj, part)
                else:
                    return expr
            return obj if obj is not None else expr
        
        safe_eval = SafeEval(self._variables)
        result = safe_eval.eval(expr)
        return result

    def safe_exec(self, code: str, output_var: Optional[str] = None) -> Any:
        allowed_names = dict(SAFE_FUNCTIONS)
        allowed_names.update(self._variables)
        
        local_vars = {'context': self._variables}
        local_vars.update(self._variables)
        
        try:
            tree = ast.parse(code, mode='exec')
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                    raise ValueError("不允许使用import语句")
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id not in allowed_names and node.func.id not in self._variables:
                            raise ValueError(f"不允许调用函数: {node.func.id}")
            
            exec(compile(tree, '<string>', 'exec'), {'__builtins__': {}}, local_vars)
            
            if output_var and 'return_value' in local_vars:
                self.set(output_var, local_vars['return_value'])
            
            return local_vars.get('return_value', None)
        except Exception as e:
            self._add_history(f"EXEC ERROR: {str(e)}")
            raise

    def _add_history(self, action: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self._history.append(f"[{timestamp}] {action}")
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

    def get_history(self) -> list:
        return self._history.copy()

    def to_json(self) -> str:
        return json.dumps(self._variables, ensure_ascii=False, indent=2, default=str)

    def from_json(self, json_str: str) -> None:
        self._variables.update(json.loads(json_str))
