import pandas as pd
import ast
import operator


__author__ = "Mikołaj Pastucha"


operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul
}

def add_virtual_column(df: pd.DataFrame, rule: str, new_column: str):
    if not new_column.replace("_", "").isalpha():
        return pd.DataFrame()

    for col in df.columns:
        if not col.replace("_", "").isalpha():
            return pd.DataFrame()
    try:
        tree = ast.parse(rule.strip(), mode="eval")
    except Exception:
        return pd.DataFrame()

    def eval_node(node):
        try:
            if isinstance(node, ast.BinOp):
                op_type = type(node.op)
                
                if op_type not in operators:
                    raise ValueError(f"Unsupported operator: {op_type}")

                left = eval_node(node.left)
                right = eval_node(node.right)

                return operators[op_type](left, right)

            elif isinstance(node, ast.Name):
                if node.id in df.columns:
                    return df[node.id]
                else:
                    raise ValueError(f"Unknown column: {node.id}")
            elif isinstance(node, ast.Constant):
                return node.value
            else:
                raise ValueError(f"Unsupported expression node: {type(node)}")
        except Exception  as e:
            raise e

    try:
        result = eval_node(tree.body)
        new_df = df.copy()
        new_df[new_column] = result
        return new_df
    except Exception:
        return pd.DataFrame()
