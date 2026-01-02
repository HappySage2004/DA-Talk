from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QTreeWidget, QTreeWidgetItem
)
from utils.schema_utils import infer_semantic_type


class SchemaExplorer(QWidget):
    def __init__(self, data_context):
        super().__init__()
        self.data_context = data_context

        layout = QVBoxLayout(self)

        self.title = QLabel("Dataset Schema")
        self.title.setStyleSheet("font-weight: bold;")
        layout.addWidget(self.title)

        self.summary = QLabel("No dataset loaded")
        layout.addWidget(self.summary)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Column", "Type", "Semantic"])
        layout.addWidget(self.tree)

        self.data_context.data_loaded.connect(self.refresh)

    def refresh(self):
        dataset = self.data_context.active_dataset()
        if not dataset:
            return

        df = dataset.df
        self.tree.clear()

        self.summary.setText(
            f"{len(df)} rows × {len(df.columns)} columns"
        )

        for col in df.columns:
            dtype = str(df[col].dtype)
            semantic = infer_semantic_type(df[col])

            item = QTreeWidgetItem([
                col,
                dtype,
                semantic
            ])
            self.tree.addTopLevelItem(item)
