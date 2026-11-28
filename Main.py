from pathlib import Path
import sys

from About import AboutWindow
from Graph import GraphWindow

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QAbstractSpinBox,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QLabel,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class HeatTransfer(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setupUI()
        self.graph_window: GraphWindow | None = None
        self.about_window: AboutWindow | None = None

    def setupUI(self) -> None:
        self.setWindowTitle("Heat Transfer")
        
        layout = QGridLayout(self)
        layout.setContentsMargins(10, 20, 10, 20)
        layout.setHorizontalSpacing(0)
        layout.setVerticalSpacing(18)
        layout.setColumnStretch(2, 1)

        conductivity_label = QLabel("Conductivity")
        self.conductivity_spinbox = self._double_spinbox(
            minimum=0.01, maximum=1_000_000, value=1.00, suffix=" J/s°C"
        )
        conductivity_layout = QVBoxLayout()
        conductivity_layout.setContentsMargins(0, 0, 0, 0)
        conductivity_layout.setSpacing(4)
        conductivity_layout.addStretch (1)
        conductivity_layout.addWidget(
            conductivity_label, alignment=Qt.AlignmentFlag.AlignCenter
        )
        conductivity_layout.addWidget(self.conductivity_spinbox, alignment=Qt.AlignmentFlag.AlignCenter)
        conductivity_layout.addSpacing(8)

        self.left_slider = self._slider()
        self.right_slider = self._slider()
        self.left_slider_temp = self._integer_spinbox(
            minimum=0, maximum=200, value=0, suffix=" °C", read_only=True
        )
        self.right_slider_temp = self._integer_spinbox(
            minimum=0, maximum=200, value=0, suffix=" °C", read_only=True
        )
        self.left_exact_temp = self._double_spinbox(
            minimum=0, maximum=200, value=0, suffix=" °C", read_only=True
        )
        self.right_exact_temp = self._double_spinbox(
            minimum=0, maximum=200, value=0, suffix=" °C", read_only=True
        )

        self.left_body = self._body_rectangle ()
        self.right_body = self._body_rectangle ()

        layout.addWidget(self.left_slider, 1, 0, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.left_body, 1, 1)
        layout.addWidget(self.right_body, 1, 4)
        layout.addWidget(self.right_slider, 1, 5, alignment=Qt.AlignmentFlag.AlignLeft)

        connector = QFrame()
        connector.setObjectName("connector")
        connector.setFixedHeight(26)
        conductivity_layout.addWidget(connector)
        conductivity_layout.addStretch (2)
        layout.addLayout(conductivity_layout, 1, 2, 1, 2)

        left_values = self._values_layout(
            self.left_slider_temp,
            self.left_exact_temp,
            "left",
        )
        right_values = self._values_layout(
            self.right_slider_temp,
            self.right_exact_temp,
            "right",
        )
        layout.addLayout(left_values, 2, 0, 1, 2)
        layout.addLayout(right_values, 2, 3, 1, 2)

        self.start_button = QPushButton("Start")
        self.start_button.setCheckable(True)
        self.graphs_button = QPushButton("Graphs")
        self.about_button = QPushButton("About")

        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(10)
        buttons_layout.addWidget(self.start_button)
        buttons_layout.addWidget(self.graphs_button)
        buttons_layout.addWidget(self.about_button)
        layout.addLayout(buttons_layout, 2, 2, alignment=Qt.AlignmentFlag.AlignCenter)

        self.left_slider.valueChanged.connect(self._sync_left_temperature)
        self.left_slider.valueChanged.connect(self.on_left_slider_changed)
        self.right_slider.valueChanged.connect(self._sync_right_temperature)
        self.right_slider.valueChanged.connect(self.on_right_slider_changed)
        self.start_button.toggled.connect(self.on_start_toggled)
        self.graphs_button.clicked.connect(self.on_graphs_clicked)
        self.about_button.clicked.connect(self.on_about_clicked)


    @staticmethod
    def _slider() -> QSlider:
        slider = QSlider(Qt.Orientation.Vertical)
        slider.setRange(0, 200)
        slider.setValue(0)
        slider.setFixedSize(32, 220)
        return slider

    @staticmethod
    def _body_rectangle() -> QFrame:
        body = QFrame()
        body.setObjectName("body")
        body.setFixedSize(145, 220)
        return body

    @staticmethod
    def _double_spinbox(
        *,
        minimum: float,
        maximum: float,
        value: float,
        suffix: str = "",
        read_only: bool = False,
    ) -> QDoubleSpinBox:
        spinbox = QDoubleSpinBox()
        spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        spinbox.setRange(minimum, maximum)
        spinbox.setDecimals(2)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.setReadOnly(read_only)
        spinbox.setMinimumWidth(145)
        return spinbox

    @staticmethod
    def _integer_spinbox(
        *,
        minimum: int,
        maximum: int,
        value: int,
        suffix: str = "",
        read_only: bool = False,
    ) -> QSpinBox:
        spinbox = QSpinBox()
        spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        spinbox.setRange(minimum, maximum)
        spinbox.setValue(value)
        spinbox.setSuffix(suffix)
        spinbox.setReadOnly(read_only)
        spinbox.setMinimumWidth(145)
        return spinbox

    def _values_layout(
        self,
        slider_temperature: QSpinBox,
        exact_temperature: QDoubleSpinBox,
        side: str,
    ) -> QGridLayout:
        mass = self._double_spinbox(
            minimum=0.01, maximum=1_000_000, value=10.00, suffix=" kg"
        )
        heat_capacity = self._double_spinbox(
            minimum=0.01, maximum=1_000_000, value=0.40, suffix=" J/kg°C"
        )
        setattr(self, f"{side}_mass", mass)
        setattr(self, f"{side}_heat_capacity", heat_capacity)

        values = QGridLayout()
        values.setHorizontalSpacing(12)
        values.setVerticalSpacing(8)
        rows = (
            ("Slider Temp.", slider_temperature),
            ("Exact Temp.", exact_temperature),
            ("Mass", mass),
            ("H. Cap.", heat_capacity),
        )
        for row, (label, spinbox) in enumerate(rows):
            values.addWidget(QLabel(label), row, 0)
            values.addWidget(spinbox, row, 1)
        return values

    def _sync_left_temperature(self, value: int) -> None:
        self.left_slider_temp.setValue(value)
        self.left_exact_temp.setValue(float(value))

    def _sync_right_temperature(self, value: int) -> None:
        self.right_slider_temp.setValue(value)
        self.right_exact_temp.setValue(float(value))

    def on_left_slider_changed(self, value: int) -> None:
        pass

    def on_right_slider_changed(self, value: int) -> None:
        pass

    def on_start_toggled(self, checked: bool) -> None:
        pass

    def on_graphs_clicked(self) -> None:
        if self.graph_window is None:
            self.graph_window = GraphWindow(self)
        self.graph_window.show()
        self.graph_window.raise_()

    def on_about_clicked(self) -> None:
        if self.about_window is None:
            self.about_window = AboutWindow()
        self.about_window.show()
        self.about_window.raise_()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(
        Path(__file__).with_name("style.css").read_text(encoding="utf-8")
    )
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())
