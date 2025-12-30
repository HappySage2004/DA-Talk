import pandas as pd

def build_prompt(query: str, df: pd.DataFrame) -> str:
    columns = []
    for col, dtype in df.dtypes.items():
        columns.append(f"- {col}: {dtype}")

    schema = "\n".join(columns)

    prompt= f"""
            You are a data analysis code generator.

            You are given:
            - A pandas DataFrame named df
            - The user question below
            - The DataFrame schema

            Your task:
            - Return ONE valid Python expression only
            - The expression must operate on df
            - Do not import anything
            - Do not define variables
            - Do not use lambda, loops, or comprehensions
            - Use only pandas operations
            - Do not add explanations or formatting

            Allowed examples:
            df.head(10)
            df.groupby("col").mean()
            df["col"].value_counts()

            Schema:
            {schema}

            User question:
            {query}

            Return ONLY the Python expression.
            """
    return prompt
