import ast


class UnsafeCodeError(Exception):
    pass


ALLOWED_METHODS = {
    "head", "describe", "mean", "sum", "count", "len",
    "groupby", "size", "reset_index", "sort_values",
    "min", "max", "median", "value_counts", "unique", "nunique",
    "dropna", "fillna", "isnull", "notnull", "astype",
    "merge", "join", "concat", "apply", "map", "filter",
    "drop", "rename", "pivot", "pivot_table", "select_dtypes",
}

ALLOWED_NAMES = {"df", "pd"}


class SafetyVisitor(ast.NodeVisitor):
    def visit_Import(self, node):
        raise UnsafeCodeError("Import statements are not allowed")

    def visit_ImportFrom(self, node):
        raise UnsafeCodeError("Import statements are not allowed")

    def visit_Call(self, node):
        # Allow df.method(...)
        if isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            if attr.startswith("_"):
                raise UnsafeCodeError("Private attributes are not allowed")
            if attr not in ALLOWED_METHODS:
                raise UnsafeCodeError(f"Method '{attr}' is not allowed")

        # Block calling names like exec(), open()
        # elif isinstance(node.func, ast.Name):
        #     raise UnsafeCodeError(f"Calling '{node.func.id}' is not allowed")

        self.generic_visit(node)

    def visit_Attribute(self, node):
        if node.attr.startswith("_"):
            raise UnsafeCodeError("Private attributes are not allowed")
        self.generic_visit(node)

    # def visit_Name(self, node):
    #     if node.id not in ALLOWED_NAMES:
    #         raise UnsafeCodeError(f"Name '{node.id}' is not allowed")

    def visit_Lambda(self, node):
        raise UnsafeCodeError("Lambda expressions are not allowed")

    def visit_FunctionDef(self, node):
        raise UnsafeCodeError("Function definitions are not allowed")

    def visit_While(self, node):
        raise UnsafeCodeError("Loops are not allowed")

    def visit_For(self, node):
        raise UnsafeCodeError("Loops are not allowed")

    def visit_ListComp(self, node):
        raise UnsafeCodeError("Comprehensions are not allowed")

    def visit_DictComp(self, node):
        raise UnsafeCodeError("Comprehensions are not allowed")

    def visit_SetComp(self, node):
        raise UnsafeCodeError("Comprehensions are not allowed")


def validate_code(code: str):
    try:
        tree = ast.parse(code, mode="eval")
    except SyntaxError as e:
        raise UnsafeCodeError(f"Syntax error: {e}")

    SafetyVisitor().visit(tree)
