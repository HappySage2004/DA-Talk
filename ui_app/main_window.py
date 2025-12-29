from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QListWidget, QPushButton, QSplitter, QLabel, QFileDialog
)
from PySide6.QtCore import Qt

from notebook_area import NotebookArea
from data_context import DataContext


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DS Talk - Data Science Assistant")
        self.resize(1400, 900)

        central = QWidget()
        self.setCentralWidget(central)

        self.data_context = DataContext()
        self.dataset_label = QLabel("No dataset loaded")

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        splitter.addWidget(self._create_left_pane())
        splitter.addWidget(self._create_center_pane())
        splitter.addWidget(self._create_right_pane())

        splitter.setSizes([80, 1000, 250])

    def _create_left_pane(self):
        pane = QWidget()
        pane.setFixedWidth(80)
        layout = QVBoxLayout(pane)
        layout.setAlignment(Qt.AlignTop)

        sidebar = QListWidget()
        sidebar.addItem("📂")
        sidebar.addItem("💬")
        sidebar.addItem("📊")
        sidebar.addItem("⚙️")

        sidebar.setSpacing(10)
        layout.addWidget(sidebar)
        return pane

    def _create_center_pane(self):
        container = QWidget()
        layout = QVBoxLayout(container)

        self.notebook = NotebookArea(self.data_context)
        layout.addWidget(self.notebook)

        add_block_btn = QPushButton("+ Add Block")
        add_block_btn.clicked.connect(self.notebook.add_block)
        layout.addWidget(add_block_btn)

        return container

    def _create_right_pane(self):
        pane = QWidget()
        layout = QVBoxLayout(pane)

        load_btn = QPushButton("Load CSV")
        load_btn.clicked.connect(self.load_csv)
        layout.addWidget(load_btn)
        layout.addWidget(self.dataset_label)

        layout.addWidget(QLabel("AI Tools (Coming Soon)"))
        return pane

    def load_csv(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open CSV", "", "CSV Files (*.csv)"
        )
        if path:
            self.data_context.load_csv(path)
            self.dataset_label.setText(self.data_context.summary())
