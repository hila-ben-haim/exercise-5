from pathlib import Path
import sys

from About import AboutWindow
from Graph import GraphWindow
from Body import Body

from PySide6.QtCore import Qt, QTimer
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
        self.graph_window: GraphWindow = None 
        self.about_window: AboutWindow = None

        self.dt = 0.1
        self.elapsed_time = 0.0
        self.left_body_1: Body = None
        self.right_body_2:Body= None
        self.time_history: list [float]= []
        self.left_temp_history: list[float] = []
        self.right_temp_history: list[float] = []

        self.timer = QTimer(self)
        self.timer.setInterval(int(self.dt * 1000))
        self.timer.timeout.connect(self.on_timer_tick)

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
        self._update_body_color(self.left_body, float(value))

    def on_right_slider_changed(self, value: int) -> None:
        self._update_body_color(self.right_body, float(value))

    def on_start_toggled(self, checked: bool) -> None:
        if checked:
            self.start_button.setText("Stop")
            self._set_inputs_enabled(False)

            time1 = self.left_exact_temp.value()
            time2 = self.right_exact_temp.value()
            mass1 = self.left_mass.value()
            mass2 = self.left_mass.value()
            capacity1 = self.left_heat_capacity.value()
            capacity2 = self.right_heat_capacity.value()

            self.left_body_1 = Body(mass1, capacity1, time1)
            self.left_body_2 = Body(mass2, capacity2, time2)

            self.elapsed_time = 0.0
            self.time_history = [0.0]
            self.left_temp_history = [time1]
            self.right_temp_history = [time2]

            self.timer.start()
        else:
            self.start_button.setText("Start")
            self.timer.stop()
            self._set_inputs_enabled(True)

    def on_timer_tick(self):
        if self.left_body_obj is None or self.right_body_obj is None:
            return

        k = self.conductivity_spinbox.value()
        time1 = self.left_body_obj.temperature
        time2 = self.right_body_obj.temperature

        delta_q = k * (time1 - time2) * self.dt
        new_time1 = self.left_body_1.add_heat(-delta_q)
        new_time2 = self.right_body_2.add_heat(delta_q)

        self.elapsed_time = round(self.elapsed_time + self.dt, 2)
        self.time_history.append(self.elapsed_time)
        self.left_temp_history.append(new_time1)
        self.right_temp_history.append(new_time2)

        self._update_body_ui(self.left_slider, self.left_slider_temp, self.left_exact_temp, self.left_body, new_time1)
        self._update_body_ui(self.right_slider, self.right_slider_temp, self.right_exact_temp, self.right_body, new_time2)

    def _update_body_ui(self, slider: QSlider,slider_temp: QSpinBox,exact_temp: QDoubleSpinBox,body_frame: QFrame,temp: float,):
        clamped_int = max(0, min(200, round(temp)))
        slider.blockSignals(True)
        slider.setValue(clamped_int)
        slider.blockSignals(False)

        slider_temp.setValue(clamped_int)
        exact_temp.setValue(temp)
        self._update_body_color(body_frame, temp)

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

    @staticmethod
    def _update_body_color(body_frame: QFrame, temp: float):
        ratio = max(0.0, min(1.0, temp / 200.0))
        red = int(ratio * 255)
        body_frame.setStyleSheet(f"background-color: rgb({red}, 0, 0); border-radius: 12px;")

    def _set_inputs_enabled(self, enabled: bool):
        self.left_slider.setEnabled(enabled)
        self.right_slider.setEnabled(enabled)
        self.left_mass.setEnabled(enabled)
        self.right_mass.setEnabled(enabled)
        self.left_heat_capacity.setEnabled(enabled)
        self.right_heat_capacity.setEnabled(enabled)
        self.conductivity_spinbox.setEnabled(enabled)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(
        Path(__file__).with_name("style.css").read_text(encoding="utf-8")
    )
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())
