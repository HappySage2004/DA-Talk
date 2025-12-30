from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout,
    QTextEdit, QPushButton, QLabel, QFrame
)
from PySide6.QtCore import Signal, QTimer


from result_renderer import ResultRenderer
from executor.executor_client import ExecutorWorker
from services.gemini_llm_service import GeminiClient
from controller import QueryController



class NotebookBlock(QFrame):
    request_delete = Signal(object)
    request_move_up = Signal(object)
    request_move_down = Signal(object)

    IDLE    = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    ERROR   = "error"

    state_changed = Signal()

    def __init__(self, data_context):
        super().__init__()
        self.data_context = data_context
        self.state = self.IDLE
        self.llm_client = GeminiClient()
        self.controller = QueryController(self.data_context, self.llm_client)
        self.worker = None


        self.setStyleSheet("""
                           QFrame {
                                    background-color: #1e1e1e;
                                    border: 1px solid #ffb700;
                                    border-radius: 8px;
                                  }
                            """)

        layout = QVBoxLayout(self)


        # ── Header ─────────────────────────
        header = QHBoxLayout()

        self.status_dot = QLabel("●")
        self.status_label = QLabel("Idle")

        move_up = QPushButton("↑")
        move_down = QPushButton("↓")
        delete = QPushButton("✕")

        move_up.clicked.connect(lambda: self.request_move_up.emit(self))
        move_down.clicked.connect(lambda: self.request_move_down.emit(self))
        delete.clicked.connect(lambda: self.request_delete.emit(self))

        for b in (move_up, move_down, delete):
            b.setFixedWidth(28)

        header.addWidget(self.status_dot)
        header.addWidget(self.status_label)
        header.addStretch()
        header.addWidget(move_up)
        header.addWidget(move_down)
        header.addWidget(delete)

        layout.addLayout(header)


        # ── Input ──────────────────────────
        self.query_input = QTextEdit()
        self.query_input.setPlaceholderText("Ask a question about your data…")
        self.query_input.setFixedHeight(80)
        layout.addWidget(self.query_input)


        # ── Buttons ────────────────────────
        actions = QHBoxLayout()
        self.run_btn = QPushButton("Run")
        self.run_btn.clicked.connect(self.run_query)

        self.toggle_code_btn = QPushButton("Show Code")
        self.toggle_code_btn.setCheckable(True)
        self.toggle_code_btn.clicked.connect(self.toggle_code)

        actions.addWidget(self.run_btn)
        actions.addWidget(self.toggle_code_btn)
        actions.addStretch()
        layout.addLayout(actions)


        # ── Results ────────────────────────
        self.renderer = ResultRenderer()
        layout.addWidget(self.renderer)


        # ── Code view ──────────────────────
        self.code_view = QTextEdit()
        self.code_view.setReadOnly(True)
        self.code_view.setVisible(False)
        layout.addWidget(self.code_view)

        self._set_state(self.IDLE)


    # ── State handling ────────────────────
    def _set_state(self, state):
        self.state = state
        colors = {
            self.IDLE: "#888",
            self.RUNNING: "#e5c07b",
            self.SUCCESS: "#98c379",
            self.ERROR: "#e06c75",
        }
        self.status_dot.setStyleSheet(f"color: {colors[state]}")
        self.status_label.setText(state.capitalize())
        self.run_btn.setEnabled(state != self.RUNNING)


    # ── UI actions ────────────────────────
    def toggle_code(self, checked):
        self.code_view.setVisible(checked)
        self.toggle_code_btn.setText("Hide Code" if checked else "Show Code")


    def run_query(self):
        if not self.data_context.is_loaded():
            self.renderer.show_error("No dataset loaded.")
            return

        query = self.query_input.toPlainText().strip()
        if not query:
            return

        self._set_state(self.RUNNING)
        self.renderer.clear()

        code = self.controller.generate_code(query)
        self.code_view.setText(code)

        self.worker = ExecutorWorker(
            csv_path=self.data_context.path,
            code=code
        )

        self.worker.success.connect(self.on_success)
        self.worker.error.connect(self.on_error)
        self.worker.start()


    def to_dict(self):
        return {
            "query": self.query_input.toPlainText(),
            "state": self.state,
            "code": self.code_view.toPlainText(),
            "code_visible": self.code_view.isVisible(),
        }

    def from_dict(self, data: dict):
        self.query_input.setText(data.get("query", ""))
        self.code_view.setText(data.get("code", ""))

        code_visible = data.get("code_visible", False)
        self.code_view.setVisible(code_visible)
        self.toggle_code_btn.setChecked(code_visible)
        self.toggle_code_btn.setText("Hide Code" if code_visible else "Show Code")

        state = data.get("state", self.IDLE)
        self._set_state(state)


    def on_success(self, output):
        if output["type"] == "text":
            self.renderer.show_text(output["data"])
        elif output["type"] == "table":
            import pandas as pd
            df = pd.DataFrame(output["data"])
            self.renderer.show_table(df)

        self.state_changed.emit()
        self._set_state(self.SUCCESS)


    def on_error(self, message):
        self.renderer.show_error(message)
        self.state_changed.emit()
        self._set_state(self.ERROR)

