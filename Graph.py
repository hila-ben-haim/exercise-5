from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

class GraphWindow(QWidget):
    def __init__(self, main_window: QWidget) -> None:
        super().__init__()
        self.main_window = main_window
        self.setWindowTitle("Graph Window")
        self.resize(620, 380)
        self.setupUI()

    def setupUI(self) -> None:
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        self.figure = Figure(figsize=(4.5, 3.5), facecolor="#f0f0f0")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.ax = self.figure.add_subplot(111)
        self._reset_axes()
        main_layout.addWidget(self.canvas, stretch=1)

        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(10)
        controls_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.body_combo = QComboBox()
        self.body_combo.addItems(["Body 1", "Body 2"])
        self.body_combo.setMinimumWidth(130)

        self.draw_button = QPushButton("Draw")
        self.clear_button = QPushButton("Clear")
        self.export_button = QPushButton("Export to CSV")

        controls_layout.addWidget(self.body_combo)
        controls_layout.addWidget(self.draw_button)
        controls_layout.addWidget(self.clear_button)
        controls_layout.addWidget(self.export_button)

        main_layout.addLayout(controls_layout)

        self.draw_button.clicked.connect(self.on_draw_clicked)
        self.clear_button.clicked.connect(self.on_clear_clicked)
        self.export_button.clicked.connect(self.on_export_clicked)

    def _reset_axes(self) -> None:
        self.ax.clear()
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.set_xlim(0.0, 1.0)
        self.ax.set_ylim(0.0, 1.0)
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.figure.tight_layout()

    def on_draw_clicked(self) -> None:
        pass

    def on_clear_clicked(self) -> None:
        self._reset_axes()
        self.canvas.draw()

    def on_export_clicked(self) -> None:
        pass