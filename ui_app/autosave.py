from PySide6.QtCore import QObject, QTimer
from pathlib import Path


class AutosaveManager(QObject):
    def __init__(self, notebook, interval_ms=1500):
        super().__init__()
        self.notebook = notebook
        self.path = Path(".autosave.json")

        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.setInterval(interval_ms)
        self.timer.timeout.connect(self._save)

    def request(self):
        # Restart debounce timer
        self.timer.start()

    def _save(self):
        try:
            self.notebook.save_state(self.path)
            # Optional: print("Autosaved")
        except Exception as e:
            # Never crash app on autosave failure
            print("Autosave failed:", e)

    def has_autosave(self):
        return self.path.exists()

    def load(self):
        if self.has_autosave():
            self.notebook.load_state(self.path)
