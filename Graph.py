import csv
import os

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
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

        self.figure = Figure(figsize=(4.5, 3.5), facecolor="#f3f4f6")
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
        self.ax.set_ylim(0.0, 205.0)
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.figure.tight_layout()

    def on_draw_clicked(self) -> None:
        times = getattr(self.main_window, "time_history", [])
        if not times:
            return

        selected = self.body_combo.currentText()
        if selected == "Body 1":
            temps = self.main_window.body1_temp_history
            color = "red"
        else:
            temps = self.main_window.body2_temp_history
            color = "blue"

        for line in list(self.ax.lines):
            if line.get_label() == selected:
                line.remove()

        self.ax.plot(times, temps, color=color, linewidth=2, label=selected)
        self.ax.set_xlim(0.0, max(times) if max(times) > 0 else 1.0)
        self.ax.legend()
        self.figure.tight_layout()
        self.canvas.draw()

    def on_clear_clicked(self) -> None:
        self._reset_axes()
        self.canvas.draw()

    def on_export_clicked(self) -> None:
        times = getattr(self.main_window, "time_history", [])
        if not times:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Simulation Data",
            "heat_transfer_data.csv",
            "CSV Files (*.csv)",
        )
        if not file_path:
            return

        with open(file_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(
                ["Time (s)", "Body 1 Temperature (°C)", "Body 2 Temperature (°C)"]
            )
            for t, t1, t2 in zip(
                times,
                self.main_window.body1_temp_history,
                self.main_window.body2_temp_history,
            ):
                writer.writerow([t, round(t1, 4), round(t2, 4)])

        os.startfile(file_path)