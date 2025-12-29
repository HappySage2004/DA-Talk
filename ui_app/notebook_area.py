from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea
from notebook_block import NotebookBlock


class NotebookArea(QScrollArea):
    def __init__(self, data_context):
        super().__init__()
        self.data_context = data_context
        self.setWidgetResizable(True)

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

        self.layout.insertWidget(self.layout.count() - 1, block)

    def delete_block(self, block):
        block.setParent(None)
        block.deleteLater()

    def move_up(self, block):
        i = self.layout.indexOf(block)
        if i > 0:
            self.layout.removeWidget(block)
            self.layout.insertWidget(i - 1, block)

    def move_down(self, block):
        i = self.layout.indexOf(block)
        if i < self.layout.count() - 2:
            self.layout.removeWidget(block)
            self.layout.insertWidget(i + 1, block)
