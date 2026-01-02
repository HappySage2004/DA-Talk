import pandas as pd


class Dataset:
    def __init__(self, name: str, path: str):
        self.name = name
        self.path = path
        self.df = pd.read_csv(path)

    def summary(self):
        return f"{len(self.df)} rows × {len(self.df.columns)} columns"
