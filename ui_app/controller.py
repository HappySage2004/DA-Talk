from executor.safety import validate_code, UnsafeCodeError
from agents.llm_prompt import build_prompt


class QueryController:
    def __init__(self, data_context, llm_client, max_retries=3):
        self.data_context = data_context
        self.llm = llm_client
        self.max_retries = max_retries


    def generate_code(self, user_query: str) -> str:
        dataset = self.data_context.active_dataset()
        if dataset is None:
            raise RuntimeError("No active dataset selected.")

        df = dataset.df
        error_feedback = ""

        for attempt in range(self.max_retries):
            prompt = build_prompt(query=user_query + error_feedback, df=df)

            code = self.llm.generate_response(prompt)

            try:
                validate_code(code)
                return code

            except UnsafeCodeError as e:
                error_feedback = (
                    f"\n\nThe previous code was rejected for this reason:\n"
                    f"{str(e)}\n"
                    f"Generate a NEW expression that follows the rules."
                )
                print(f"WARNING -- Attempt {attempt + 1} failed safety check: {e}")

        print("ERROR -- Failed to generate safe code after multiple attempts.")
        raise RuntimeError("Failed to generate safe code after multiple attempts.")
        
