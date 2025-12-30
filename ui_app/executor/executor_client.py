import subprocess
import json
import sys, os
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

            current_dir = os.path.dirname(os.path.abspath(__file__))
            runner_path = os.path.join(current_dir, "runner.py")

            proc = subprocess.run(
                [sys.executable, runner_path],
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
            print(f"ERROR -- occured while running executor worker -- {str(e)}")
            self.error.emit(str(e))
