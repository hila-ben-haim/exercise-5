from pathlib import Path
import sys

from About import AboutWindow
from Body import Body
from Graph import GraphWindow

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QAbstractSpinBox,
    QCheckBox,
    QComboBox,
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

MATERIALS = {
    "Custom": None,
    "Copper (Cu)": 0.39,
    "Aluminum (Al)": 0.90,
    "Iron (Fe)": 0.45,
    "Glass": 0.84,
    "Water (H₂O)": 4.18,
}


class HeatTransfer(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setupUI()
        self.graph_window = None
        self.about_window = None

        self.dt = 0.1
        self.counter = 0
        self.body_1 = None
        self.body_2 = None

        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer(self)
        self.timer.setInterval(int(self.dt * 1000))
        self.timer.timeout.connect(self.on_timer_tick)

    def setupUI(self) -> None:
        self.setWindowTitle("Heat Transfer")
        self.setMinimumWidth(880)

        layout = QGridLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setHorizontalSpacing(14)
        layout.setVerticalSpacing(16)
        layout.setColumnStretch(2, 1)
        layout.setColumnStretch(3, 1)

        conductivity_label = QLabel("Conductivity")
        self.conductivity_spinbox = self._double_spinbox(
            minimum=0.01, maximum=1_000_000, value=1.00, suffix=" J/s°C"
        )
        self.status_label = QLabel("Ready  |  t = 0.0 s")
        self.status_label.setObjectName("statusLabel")

        conductivity_layout = QVBoxLayout()
        conductivity_layout.setContentsMargins(0, 0, 0, 0)
        conductivity_layout.setSpacing(6)
        conductivity_layout.addStretch(1)
        conductivity_layout.addWidget(
            self.status_label, alignment=Qt.AlignmentFlag.AlignCenter
        )
        conductivity_layout.addSpacing(6)
        conductivity_layout.addWidget(
            conductivity_label, alignment=Qt.AlignmentFlag.AlignCenter
        )
        conductivity_layout.addWidget(
            self.conductivity_spinbox, alignment=Qt.AlignmentFlag.AlignCenter
        )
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

        self.left_body = self._body_rectangle()
        self.right_body = self._body_rectangle()

        layout.addWidget(self.left_slider, 1, 0, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.left_body, 1, 1)
        layout.addWidget(self.right_body, 1, 4)
        layout.addWidget(self.right_slider, 1, 5, alignment=Qt.AlignmentFlag.AlignLeft)

        self.connector = QFrame()
        self.connector.setObjectName("connector")
        self.connector.setFixedHeight(26)
        conductivity_layout.addWidget(self.connector)
        conductivity_layout.addStretch(2)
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
        layout.addLayout(right_values, 2, 4, 1, 2)

        self.auto_stop_checkbox = QCheckBox("Auto-stop at equilibrium")
        self.auto_stop_checkbox.setChecked(True)

        self.start_button = QPushButton("Start")
        self.start_button.setCheckable(True)
        self.graphs_button = QPushButton("Graphs")
        self.about_button = QPushButton("About")

        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(10)
        buttons_layout.addWidget(
            self.auto_stop_checkbox, alignment=Qt.AlignmentFlag.AlignCenter
        )
        buttons_layout.addWidget(self.start_button)
        buttons_layout.addWidget(self.graphs_button)
        buttons_layout.addWidget(self.about_button)
        layout.addLayout(
            buttons_layout, 2, 2, 1, 2, alignment=Qt.AlignmentFlag.AlignCenter
        )

        self.left_slider.valueChanged.connect(self._sync_left_temperature)
        self.left_slider.valueChanged.connect(self.on_left_slider_changed)
        self.right_slider.valueChanged.connect(self._sync_right_temperature)
        self.right_slider.valueChanged.connect(self.on_right_slider_changed)
        self.start_button.toggled.connect(self.on_start_toggled)
        self.graphs_button.clicked.connect(self.on_graphs_clicked)
        self.about_button.clicked.connect(self.on_about_clicked)

        self.left_slider.setValue(200)
        self._update_connector_gradient()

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
        spinbox.setFixedWidth(135)
        spinbox.setFixedHeight(28)
        if read_only:
            spinbox.setObjectName("readonlyBox")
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
        spinbox.setFixedWidth(135)
        spinbox.setFixedHeight(28)
        if read_only:
            spinbox.setObjectName("readonlyBox")
        return spinbox

    def _values_layout(
        self,
        slider_temperature: QSpinBox,
        exact_temperature: QDoubleSpinBox,
        side: str,
    ) -> QGridLayout:
        material_combo = QComboBox()
        material_combo.addItems(list(MATERIALS.keys()))
        material_combo.setFixedWidth(135)
        material_combo.setFixedHeight(28)

        mass = self._double_spinbox(
            minimum=0.01, maximum=1_000_000, value=10.00, suffix=" kg"
        )
        heat_capacity = self._double_spinbox(
            minimum=0.01, maximum=1_000_000, value=0.40, suffix=" J/kg°C"
        )
        heater = self._double_spinbox(
            minimum=-100_000, maximum=100_000, value=0.00, suffix=" W"
        )

        setattr(self, f"{side}_material", material_combo)
        setattr(self, f"{side}_mass", mass)
        setattr(self, f"{side}_heat_capacity", heat_capacity)
        setattr(self, f"{side}_heater", heater)

        material_combo.currentTextChanged.connect(
            lambda name, s=side: self._on_material_changed(s, name)
        )
        heat_capacity.valueChanged.connect(
            lambda _val, s=side: self._on_manual_hcap_changed(s)
        )

        values = QGridLayout()
        values.setHorizontalSpacing(10)
        values.setVerticalSpacing(8)
        rows = (
            ("Material", material_combo),
            ("Slider Temp.", slider_temperature),
            ("Exact Temp.", exact_temperature),
            ("Mass", mass),
            ("H. Cap.", heat_capacity),
            ("Heater", heater),
        )
        for row, (label, widget) in enumerate(rows):
            values.addWidget(QLabel(label), row, 0)
            values.addWidget(widget, row, 1)
        return values

    def _on_material_changed(self, side: str, material_name: str) -> None:
        hcap_val = MATERIALS.get(material_name)
        if hcap_val is not None:
            hcap_box: QDoubleSpinBox = getattr(self, f"{side}_heat_capacity")
            hcap_box.blockSignals(True)
            hcap_box.setValue(hcap_val)
            hcap_box.blockSignals(False)

    def _on_manual_hcap_changed(self, side: str) -> None:
        combo: QComboBox = getattr(self, f"{side}_material")
        combo.blockSignals(True)
        combo.setCurrentText("Custom")
        combo.blockSignals(False)

    def _sync_left_temperature(self, value: int) -> None:
        self.left_slider_temp.setValue(value)
        self.left_exact_temp.setValue(float(value))

    def _sync_right_temperature(self, value: int) -> None:
        self.right_slider_temp.setValue(value)
        self.right_exact_temp.setValue(float(value))

    def on_left_slider_changed(self, value: int) -> None:
        self._update_body_color(self.left_body, float(value))
        self._update_connector_gradient()

    def on_right_slider_changed(self, value: int) -> None:
        self._update_body_color(self.right_body, float(value))
        self._update_connector_gradient()

    def on_start_toggled(self, checked: bool) -> None:
        if checked:
            self.start_button.setText("Stop")
            self._set_inputs_enabled(False)

            t1 = self.left_exact_temp.value()
            t2 = self.right_exact_temp.value()
            m1 = self.left_mass.value()
            m2 = self.right_mass.value()
            c1 = self.left_heat_capacity.value()
            c2 = self.right_heat_capacity.value()

            self.body_1 = Body(m1, c1, t1)
            self.body_2 = Body(m2, c2, t2)

            self.counter = 0
            self.time_history = [0.0]
            self.body1_temp_history = [t1]
            self.body2_temp_history = [t2]
            self.status_label.setText("Running  |  t = 0.0 s")

            self.timer.start()
        else:
            self.start_button.setText("Start")
            self.timer.stop()
            self._set_inputs_enabled(True)
            if "Equilibrium" not in self.status_label.text():
                current_t = round(self.counter * self.dt, 1)
                self.status_label.setText(f"Stopped  |  t = {current_t} s")

    def on_timer_tick(self) -> None:
        if self.body_1 is None or self.body_2 is None:
            return

        sigma = self.conductivity_spinbox.value()
        p1 = self.left_heater.value()
        p2 = self.right_heater.value()

        t1 = self.body_1.temperature
        t2 = self.body_2.temperature

        i1 = sigma * (t2 - t1)
        i2 = sigma * (t1 - t2)

        delta_q1 = (i1 + p1) * self.dt
        delta_q2 = (i2 + p2) * self.dt

        new_t1 = max(0.0, min(200.0, self.body_1.add_heat(delta_q1)))
        new_t2 = max(0.0, min(200.0, self.body_2.add_heat(delta_q2)))
        self.body_1.temperature = new_t1
        self.body_2.temperature = new_t2

        self.counter += 1
        current_time = round(self.counter * self.dt, 2)
        self.time_history.append(current_time)
        self.body1_temp_history.append(new_t1)
        self.body2_temp_history.append(new_t2)

        self._update_body_ui(
            self.left_slider,
            self.left_slider_temp,
            self.left_exact_temp,
            self.left_body,
            new_t1,
        )
        self._update_body_ui(
            self.right_slider,
            self.right_slider_temp,
            self.right_exact_temp,
            self.right_body,
            new_t2,
        )
        self._update_connector_gradient()
        self.status_label.setText(f"Running  |  t = {current_time:.1f} s")

        if (
            self.auto_stop_checkbox.isChecked()
            and p1 == 0.0
            and p2 == 0.0
            and abs(new_t1 - new_t2) < 0.05
        ):
            self.status_label.setText(f"Equilibrium  |  t = {current_time:.1f} s")
            self.start_button.setChecked(False)

    def _update_body_ui(
        self,
        slider: QSlider,
        slider_temp: QSpinBox,
        exact_temp: QDoubleSpinBox,
        body_frame: QFrame,
        temp: float,
    ) -> None:
        clamped_int = max(0, min(200, round(temp)))
        slider.blockSignals(True)
        slider.setValue(clamped_int)
        slider.blockSignals(False)

        slider_temp.setValue(clamped_int)
        exact_temp.setValue(temp)
        self._update_body_color(body_frame, temp)

    @staticmethod
    def _update_body_color(body_frame: QFrame, temp: float) -> None:
        ratio = max(0.0, min(1.0, temp / 200.0))
        red = int(ratio * 255)
        highlight = min(255, red + 45)
        body_frame.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, "
            f"stop:0 rgb({highlight}, 20, 20), stop:1 rgb({red}, 0, 0)); "
            f"border-radius: 14px; border: 1px solid #374151;"
        )

    def _update_connector_gradient(self) -> None:
        r1 = int(max(0.0, min(1.0, self.left_exact_temp.value() / 200.0)) * 255)
        r2 = int(max(0.0, min(1.0, self.right_exact_temp.value() / 200.0)) * 255)
        self.connector.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            f"stop:0 rgb({r1}, 40, 40), stop:1 rgb({r2}, 40, 40)); "
            f"border-radius: 5px;"
        )

    def _set_inputs_enabled(self, enabled: bool) -> None:
        self.left_slider.setEnabled(enabled)
        self.right_slider.setEnabled(enabled)
        self.left_material.setEnabled(enabled)
        self.right_material.setEnabled(enabled)
        self.left_mass.setEnabled(enabled)
        self.right_mass.setEnabled(enabled)
        self.left_heat_capacity.setEnabled(enabled)
        self.right_heat_capacity.setEnabled(enabled)
        self.conductivity_spinbox.setEnabled(enabled)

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
    style_path = Path(__file__).with_name("style.css")
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())