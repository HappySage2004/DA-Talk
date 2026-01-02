from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QMenuBar,
    QListWidget, QPushButton, QSplitter, QLabel, QFileDialog,
    QStackedWidget, QComboBox
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt

from notebook_area import NotebookArea
from data_context import DataContext
from autosave import AutosaveManager
from schema_explorer import SchemaExplorer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DA Talk - Data Analytics Assistant")
        self.resize(1400, 900)

        central = QWidget()
        self.setCentralWidget(central)

        self.data_context = DataContext()
        self.dataset_label = QLabel("No dataset loaded")
        self._create_menu()

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)

        splitter.addWidget(self._create_center_pane())
        splitter.addWidget(self._create_right_pane())

        splitter.setSizes([1000, 250])

        # #=====  Create a title bar widget  =====
        # container = QWidget()
        # container_layout = QVBoxLayout(container)
        # container_layout.setContentsMargins(0, 0, 0, 0)
        # container_layout.setSpacing(0)

        # # Create custom title bar
        # title_bar = self.create_custom_title_bar()
        # container_layout.addWidget(title_bar)


        # data context sync
        self.data_context.data_loaded.connect(self.refresh_dataset_selector)
        self.data_context.active_dataset_changed.connect(self.schema_explorer.refresh)
        self.data_context.active_dataset_changed.connect(
            lambda: self.dataset_label.setText(self.data_context.summary()))


        # autosave connectors
        self.autosave = AutosaveManager(self.notebook)
        self.notebook.structure_changed.connect(self.autosave.request)
        self._connect_block_signals()


    def _create_center_pane(self):
        container = QWidget()
        layout = QVBoxLayout(container)
        container.setStyleSheet("""
                                QWidget {
                                            background-color: #1E2328;
                                        }
                                """)


        self.views = QStackedWidget()
        self.notebook = NotebookArea(self.data_context)
        self.schema_explorer = SchemaExplorer(self.data_context)
        self.views.addWidget(self.notebook)         # index 0
        self.views.addWidget(self.schema_explorer)  # index 1

        layout.addWidget(self.views)

        add_block_btn = QPushButton("+ Add Block")
        add_block_btn.clicked.connect(self.notebook.add_block)
        layout.addWidget(add_block_btn)

        return container


    def _create_right_pane(self):
        pane = QWidget()
        layout = QVBoxLayout(pane)
        pane.setStyleSheet("""
                           QWidget {
                                    background-color: #1E2328;
                                   }
                            """)

        load_btn = QPushButton("Load CSV")
        load_btn.clicked.connect(self.load_csv)
        layout.addWidget(load_btn)
        layout.addWidget(self.dataset_label)

        # Create dataset selector
        self.dataset_selector = QComboBox()
        self.dataset_selector.currentTextChanged.connect(
            self.data_context.set_active
        )

        layout.addWidget(self.dataset_selector)

        return pane


    def switch_view(self, view_name: str):
        if view_name == "notebook":
            self.views.setCurrentWidget(self.notebook)
            self.view_notebook_action.setChecked(True)
            self.view_schema_action.setChecked(False)

        elif view_name == "schema":
            self.views.setCurrentWidget(self.schema_explorer)
            self.view_schema_action.setChecked(True)
            self.view_notebook_action.setChecked(False)


    def load_csv(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Add CSV Dataset", "", "CSV Files (*.csv)"
        )
        if path:
            self.data_context.add_csv(path)
            self.dataset_label.setText(self.data_context.summary())

    def refresh_dataset_selector(self):
        self.dataset_selector.blockSignals(True)
        self.dataset_selector.clear()
        self.dataset_selector.addItems(self.data_context.dataset_names())
        self.dataset_selector.setCurrentText(self.data_context.active_name)
        self.dataset_selector.blockSignals(False)




    def _create_menu(self):
        menubar = QMenuBar(self)
        menubar.setStyleSheet("""
                              QWidget {
                                       background-color: #1E2328;
                                      }
                              """)
        self.setMenuBar(menubar)

        # ────────────── File ─────────────────────
        file_menu = menubar.addMenu("File")

        save_action = QAction("Save Notebook", self)
        load_action = QAction("Load Notebook", self)

        save_action.triggered.connect(self.save_notebook)
        load_action.triggered.connect(self.load_notebook)

        file_menu.addAction(save_action)
        file_menu.addAction(load_action)

        # ────────────── Settings ──────────────────
        settings_menu = menubar.addMenu("Settings")

        # ────────────── Views ─────────────────────
        view_menu = menubar.addMenu("View")

        self.view_notebook_action = QAction("Notebook", self)
        self.view_schema_action = QAction("Dataset Schema", self)

        self.view_notebook_action.setCheckable(True)
        self.view_schema_action.setCheckable(True)

        # Default view
        self.view_notebook_action.setChecked(True)
        view_menu.addAction(self.view_notebook_action)
        view_menu.addAction(self.view_schema_action)

        self.view_notebook_action.triggered.connect(
            lambda: self.switch_view("notebook")
        )
        self.view_schema_action.triggered.connect(
            lambda: self.switch_view("schema")
        )


    def save_notebook(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Notebook", "", "Notebook (*.json)"
        )
        if path:
            self.notebook.save_state(path)

    def load_notebook(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Notebook", "", "Notebook (*.json)"
        )
        if path:
            self.notebook.load_state(path)

    def _connect_block_signals(self):
        for i in range(self.notebook.layout.count() - 1):
            block = self.notebook.layout.itemAt(i).widget()
            block.state_changed.connect(self.autosave.request)



    #=========  Custom Title Bar Implementation  ==========
    def create_custom_title_bar(self):
        # Create title bar widget
        title_bar = QWidget()
        title_bar.setFixedHeight(35)
        title_bar.setStyleSheet("""
            QWidget {
                background-color: #2d2d30;
                color: #cccccc;
            }
        """)
        
        layout = QHBoxLayout(title_bar)
        layout.setContentsMargins(10, 0, 0, 0)
        layout.setSpacing(0)
        
        # App icon/title (optional)
        title_label = QLabel("DA Talk - Data Analytics Assistant")
        title_label.setStyleSheet("color: #cccccc; font-size: 12px;")
        layout.addWidget(title_label)
        
        # Create menu bar and style it
        menu_bar = QMenuBar()
        menu_bar.setStyleSheet("""
            QMenuBar {
                background-color: transparent;
                color: #cccccc;
                border: none;
                padding: 0px;
                margin-left: 20px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 8px 12px;
            }
            QMenuBar::item:selected {
                background-color: #3e3e42;
            }
            QMenu {
                background-color: #2d2d30;
                color: #cccccc;
                border: 1px solid #454545;
                padding: 5px;
            }
            QMenu::item {
                padding: 5px 20px;
            }
            QMenu::item:selected {
                background-color: #094771;
            }
        """)
        
        # Add your menus
        file_menu = menu_bar.addMenu("File")
        settings_menu = menu_bar.addMenu("Settings")
        
        # Add actions to menus (example)
        # open_action = QAction("Open", self)
        # file_menu.addAction(open_action)
        
        layout.addWidget(menu_bar)
        layout.addStretch()
        
        # Window controls (minimize, maximize, close)
        self.add_window_controls(layout)
        
        return title_bar
    
    def add_window_controls(self, layout):
        # Minimize button
        min_btn = QPushButton("−")
        min_btn.setFixedSize(45, 35)
        min_btn.clicked.connect(self.showMinimized)
        min_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #3e3e42;
            }
        """)
        
        # Maximize button
        max_btn = QPushButton("□")
        max_btn.setFixedSize(45, 35)
        max_btn.clicked.connect(self.toggle_maximize)
        max_btn.setStyleSheet(min_btn.styleSheet())
        
        # Close button
        close_btn = QPushButton("×")
        close_btn.setFixedSize(45, 35)
        close_btn.clicked.connect(self.close)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #cccccc;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #e81123;
            }
        """)
        
        layout.addWidget(min_btn)
        layout.addWidget(max_btn)
        layout.addWidget(close_btn)
    
    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
    
    # Add mouse drag functionality for the title bar
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and event.position().y() < 35:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and hasattr(self, 'drag_position'):
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()