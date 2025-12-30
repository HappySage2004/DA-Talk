from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea
from PySide6.QtCore import Signal
import json
from notebook_block import NotebookBlock


class NotebookArea(QScrollArea):

    structure_changed = Signal()

    def __init__(self, data_context):
        super().__init__()
        self.data_context = data_context
        self.setWidgetResizable(True)

        self.setStyleSheet("""
            QScrollArea {
                background-color: #1e1e1e;
                border: None;
            }
        """)

        self.container = QWidget()
        self.layout = QVBoxLayout(self.container)
        self.layout.addStretch()
        self.setWidget(self.container)

        self.add_block()

    def add_block(self):
        block = NotebookBlock(self.data_context)
        block.request_delete.connect(self.delete_block)
        block.request_move_up.connect(self.move_up)
        block.request_move_down.connect(self.move_down)

        self.structure_changed.emit()
        self.layout.insertWidget(self.layout.count() - 1, block)

    def delete_block(self, block):
        block.setParent(None)
        block.deleteLater()
        self.structure_changed.emit()


    def move_up(self, block):
        i = self.layout.indexOf(block)
        if i > 0:
            self.layout.removeWidget(block)
            self.layout.insertWidget(i - 1, block)
        
        self.structure_changed.emit()


    def move_down(self, block):
        i = self.layout.indexOf(block)
        if i < self.layout.count() - 2:
            self.layout.removeWidget(block)
            self.layout.insertWidget(i + 1, block)
        
        self.structure_changed.emit()


    def save_state(self, path):
        blocks = []
        for i in range(self.layout.count() - 1):  # skip stretch
            block = self.layout.itemAt(i).widget()
            blocks.append(block.to_dict())

        with open(path, "w", encoding="utf-8") as f:
            json.dump(blocks, f, indent=2)

    def load_state(self, path):
        import json

        with open(path, "r", encoding="utf-8") as f:
            blocks_data = json.load(f)

        # Clear existing blocks
        for i in reversed(range(self.layout.count() - 1)):
            widget = self.layout.itemAt(i).widget()
            widget.setParent(None)
            widget.deleteLater()

        # Rebuild blocks
        for block_data in blocks_data:
            block = NotebookBlock(self.data_context)
            block.from_dict(block_data)

            block.request_delete.connect(self.delete_block)
            block.request_move_up.connect(self.move_up)
            block.request_move_down.connect(self.move_down)

            self.layout.insertWidget(self.layout.count() - 1, block)

