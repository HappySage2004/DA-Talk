class QueryController:
    def __init__(self, data_context):
        self.data_context = data_context

    def generate_code(self, query: str) -> str:
        # TEMP rule-based stub
        if "head" in query.lower():
            return "df.head()"
        if "count" in query.lower():
            return "len(df)"
        return "df.head()"
