import subprocess
import json
import sys
from PySide6.QtCore import QObject, Signal, QThread


class ExecutorWorker(QThread):
    success = Signal(dict)
    error = Signal(str)

    def __init__(self, csv_path, code):
        super().__init__()
        self.csv_path = csv_path
        self.code = code

    def run(self):
        try:
            payload = json.dumps({
                "csv_path": self.csv_path,
                "code": self.code
            })

            proc = subprocess.run(
                [sys.executable, "executor/runner.py"],
                input=payload,
                text=True,
                capture_output=True,
                timeout=5
            )

            result = json.loads(proc.stdout)

            if result["status"] == "success":
                self.success.emit(result["output"])
            else:
                self.error.emit(result["error"])

        except Exception as e:
            self.error.emit(str(e))
