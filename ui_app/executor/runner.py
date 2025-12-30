import sys
import json
import traceback
import pandas as pd

from safety import validate_code, UnsafeCodeError


def main():
    try:
        payload = json.loads(sys.stdin.read())

        csv_path = payload["csv_path"]
        code = payload["code"]

        df = pd.read_csv(csv_path)

        # 🔒 AST safety check
        validate_code(code)

        # Restricted globals
        allowed_globals = {
            "df": df,
            "pd": pd,
            "len": len,
        }
        # Execute code
        result = eval(code, {"__builtins__": {}}, allowed_globals)


        if isinstance(result, pd.DataFrame):
            output = {
                "type": "table",
                "data": result.head(20).to_dict(orient="records"),
                "columns": list(result.columns),
            }
        else:
            output = {
                "type": "text",
                "data": str(result),
            }

        print(json.dumps({"status": "success", "output": output}))

    except UnsafeCodeError as e:
        print(json.dumps({
            "status": "error",
            "error": f"Unsafe code: {str(e)}"
        }))
    except Exception as e:
        print(json.dumps({
            "status": "error",
            "error": str(e),
            "trace": traceback.format_exc()
        }))


if __name__ == "__main__":
    main()
