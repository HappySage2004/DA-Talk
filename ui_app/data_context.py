from PySide6.QtCore import QObject, Signal
from dataset import Dataset


class DataContext(QObject):
    data_loaded = Signal()
    active_dataset_changed = Signal()

    def __init__(self):
        super().__init__()
        self.datasets = {}           # name : Dataset
        self.active_name = None

    # ── Dataset management ──────────────────
    def add_csv(self, path: str):
        name = self._unique_name_from_path(path)
        dataset = Dataset(name, path)

        self.datasets[name] = dataset
        self.active_name = name

        self.data_loaded.emit()
        self.active_dataset_changed.emit()

    def set_active(self, name: str):
        if name in self.datasets:
            self.active_name = name
            self.active_dataset_changed.emit()

    # ── Accessors ───────────────────────────
    def is_loaded(self):
        return self.active_name is not None

    def active_dataset(self):
        if self.active_name is None:
            return None
        return self.datasets[self.active_name]

    def active_df(self):
        ds = self.active_dataset()
        return ds.df if ds else None

    def summary(self):
        ds = self.active_dataset()
        return ds.summary() if ds else "No dataset loaded"

    def dataset_names(self):
        return list(self.datasets.keys())

    # ── Helpers ─────────────────────────────
    def _unique_name_from_path(self, path: str):
        base = path.split("/")[-1].split(".")[0]
        name = base
        i = 1
        while name in self.datasets:
            name = f"{base}_{i}"
            i += 1
        return name
