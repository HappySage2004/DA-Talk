import pandas as pd
from PySide6.QtCore import QObject, Signal


class DataContext(QObject):
    data_loaded = Signal()

    def __init__(self):
        super().__init__()
        self.df = None
        self.path = None

    def load_csv(self, path):
        self.df = pd.read_csv(path)
        self.path = path
        self.data_loaded.emit()

    def is_loaded(self):
        return self.df is not None

    def summary(self):
        if self.df is None:
            return "No dataset loaded"
        return f"{len(self.df)} rows × {len(self.df.columns)} columns"
