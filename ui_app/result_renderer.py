from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem
)
from PySide6.QtCore import Qt


class ResultRenderer(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.clear()

    def clear(self):
        while self.layout.count():
            item = self.layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def show_text(self, text):
        self.clear()
        label = QLabel(text)
        label.setWordWrap(True)
        self.layout.addWidget(label)

    def show_error(self, message):
        self.clear()
        label = QLabel(message)
        label.setStyleSheet("color: #e06c75;")
        label.setWordWrap(True)
        self.layout.addWidget(label)

    def show_table(self, dataframe, max_rows=20):
        self.clear()

        table = QTableWidget()
        rows = min(len(dataframe), max_rows)
        cols = len(dataframe.columns)

        table.setRowCount(rows)
        table.setColumnCount(cols)
        table.setHorizontalHeaderLabels(
            [str(c) for c in dataframe.columns]
        )

        for r in range(rows):
            for c in range(cols):
                table.setItem(
                    r, c,
                    QTableWidgetItem(str(dataframe.iat[r, c]))
                )

        table.resizeColumnsToContents()
        self.layout.addWidget(table)
