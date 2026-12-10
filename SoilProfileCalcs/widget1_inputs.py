
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout,
    QGroupBox, QLabel, QLineEdit,
    QComboBox, QCheckBox, QPushButton,
    QSlider, QSpinBox, QDoubleSpinBox
)

from PyQt6.QtCore import Qt, pyqtSignal

from soil_layer import SoilLayer


class InputsWidget(QWidget):

    calculate_requested = pyqtSignal()
    export_png_requested = pyqtSignal()
    export_pdf_requested = pyqtSignal()
    export_excel_requested = pyqtSignal()

    def __init__(self, parent=None):

        super().__init__(parent)

        self.layers = [
            SoilLayer("Fill", 120.0, 5.0),
            SoilLayer("Clay", 110.0, 10.0),
            SoilLayer("Sand", 125.0, 15.0)
        ]

        self.current_layer = 0

        self.water_table_depth = 8.0

        self.increment = 0.5

        self.init_ui()

    # ========================================================
    # CREATE INPUT WIDGET
    # ========================================================

    def init_ui(self):

        main_layout = QVBoxLayout(self)

        self.create_layer_controls(main_layout)

        self.create_soil_property_controls(main_layout)

        self.create_profile_controls(main_layout)

        self.create_stress_at_depth_controls(main_layout)

        self.create_action_buttons(main_layout)

        main_layout.addStretch()

    # ========================================================
    # LAYER CONTROLS
    # ========================================================

    def create_layer_controls(self, main_layout):

        group = QGroupBox("Soil Layer Inputs")

        layout = QFormLayout()

        self.num_layers = QSpinBox()

        self.num_layers.setRange(1, 30)

        self.num_layers.setValue(len(self.layers))

        self.num_layers.valueChanged.connect(
            self.update_number_of_layers
        )

        layout.addRow(
            "Number of Layers:",
            self.num_layers
        )

        self.layer_selector = QComboBox()

        self.layer_selector.currentIndexChanged.connect(
            self.select_layer
        )

        layout.addRow(
            "Select Layer:",
            self.layer_selector
        )

        self.layer_enabled = QCheckBox("Layer Active")

        self.layer_enabled.stateChanged.connect(
            self.toggle_layer
        )

        layout.addRow(
            "Layer Status:",
            self.layer_enabled
        )

        group.setLayout(layout)

        main_layout.addWidget(group)

        self.refresh_layer_dropdown()

    # ========================================================
    # SOIL PROPERTY CONTROLS
    # ========================================================

    def create_soil_property_controls(self, main_layout):

        group = QGroupBox("Soil Properties")

        layout = QFormLayout()

        self.layer_name = QLineEdit()

        self.layer_name.editingFinished.connect(
            self.update_layer_properties
        )

        layout.addRow(
            "Layer Name:",
            self.layer_name
        )

        self.layer_thickness = QDoubleSpinBox()

        self.layer_thickness.setRange(0.1, 10000)

        self.layer_thickness.setDecimals(2)

        self.layer_thickness.setSuffix(" ft")

        self.layer_thickness.valueChanged.connect(
            self.update_layer_properties
        )

        layout.addRow(
            "Thickness (t):",
            self.layer_thickness
        )

        self.layer_gamma = QDoubleSpinBox()

        self.layer_gamma.setRange(0, 300)

        self.layer_gamma.setDecimals(2)

        self.layer_gamma.setSuffix(" pcf")

        self.layer_gamma.valueChanged.connect(
            self.update_layer_properties
        )

        layout.addRow(
            "Unit Weight (γ):",
            self.layer_gamma
        )

        group.setLayout(layout)

        main_layout.addWidget(group)

    # ========================================================
    # OVERALL PROFILE CONTROLS
    # ========================================================

    def create_profile_controls(self, main_layout):

        group = QGroupBox("Overall Soil Profile")

        layout = QFormLayout()

        self.water_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.water_slider.setRange(0, 1000)

        self.water_slider.setValue(80)

        self.water_slider.valueChanged.connect(
            self.update_water_table
        )

        self.water_label = QLabel("8.0 ft")

        water_layout = QVBoxLayout()

        water_layout.addWidget(self.water_slider)

        water_layout.addWidget(self.water_label)

        layout.addRow(
            "Water Table Depth:",
            water_layout
        )

        self.increment_input = QLineEdit("0.5")

        layout.addRow(
            "Increment (ft):",
            self.increment_input
        )

        group.setLayout(layout)

        main_layout.addWidget(group)

    # ========================================================
    # ACTION BUTTONS
    # ========================================================

    def create_action_buttons(self, main_layout):

        group = QGroupBox("Actions")

        layout = QVBoxLayout()

        calculate_button = QPushButton(
            "Calculate / Update Profiles"
        )

        calculate_button.clicked.connect(
            self.calculate_requested.emit
        )

        png_button = QPushButton("Export to PNG")

        png_button.clicked.connect(
            self.export_png_requested.emit
        )

        pdf_button = QPushButton("Export to PDF")

        pdf_button.clicked.connect(
            self.export_pdf_requested.emit
        )

        excel_button = QPushButton("Export to Excel")

        excel_button.clicked.connect(
            self.export_excel_requested.emit
        )

        layout.addWidget(calculate_button)

        layout.addWidget(png_button)

        layout.addWidget(pdf_button)

        layout.addWidget(excel_button)

        group.setLayout(layout)

        main_layout.addWidget(group)

    # ========================================================
    # UPDATE NUMBER OF LAYERS
    # ========================================================

    def update_number_of_layers(self, number):

        old_number = len(self.layers)

        if number > old_number:

            for i in range(old_number, number):

                self.layers.append(
                    SoilLayer(
                        name=f"Layer {i}",
                        unit_weight=120.0,
                        thickness=5.0
                    )
                )

        else:

            self.layers = self.layers[:number]

        self.current_layer = min(
            self.current_layer,
            number - 1
        )

        self.refresh_layer_dropdown()

        self.load_layer_properties()

    # ========================================================
    # REFRESH DROPDOWN
    # ========================================================

    def refresh_layer_dropdown(self):

        self.layer_selector.blockSignals(True)

        self.layer_selector.clear()

        for i in range(len(self.layers)):

            self.layer_selector.addItem(
                f"Layer {i + 1}",
                i
            )

        self.layer_selector.setCurrentIndex(
            self.current_layer
        )

        self.layer_selector.blockSignals(False)

    # ========================================================
    # SELECT LAYER
    # ========================================================

    def select_layer(self, index):

        if index < 0:
            return

        self.current_layer = index

        self.load_layer_properties()

    # ========================================================
    # LOAD LAYER PROPERTIES
    # ========================================================

    def load_layer_properties(self):

        layer = self.layers[self.current_layer]

        self.layer_name.blockSignals(True)

        self.layer_thickness.blockSignals(True)

        self.layer_gamma.blockSignals(True)

        self.layer_enabled.blockSignals(True)

        self.layer_name.setText(layer.name)

        self.layer_thickness.setValue(
            layer.thickness
        )

        self.layer_gamma.setValue(
            layer.unit_weight
        )

        self.layer_enabled.setChecked(
            layer.enabled
        )

        self.layer_name.blockSignals(False)

        self.layer_thickness.blockSignals(False)

        self.layer_gamma.blockSignals(False)

        self.layer_enabled.blockSignals(False)

    # ========================================================
    # UPDATE LAYER PROPERTIES
    # ========================================================

    def update_layer_properties(self, *args):

        if not self.layers:
            return

        layer = self.layers[self.current_layer]

        layer.name = self.layer_name.text()

        layer.thickness = self.layer_thickness.value()

        layer.unit_weight = self.layer_gamma.value()

    # ========================================================
    # ENABLE / DISABLE LAYER
    # ========================================================

    def toggle_layer(self, state):

        self.layers[self.current_layer].enabled = (
            state == Qt.CheckState.Checked.value
        )

    # ========================================================
    # UPDATE WATER TABLE
    # ========================================================

    def update_water_table(self, value):

        self.water_table_depth = value / 10.0

        self.water_label.setText(
            f"{self.water_table_depth:.1f} ft"
        )

    # ========================================================
    # GET INPUT DATA
    # ========================================================

    def get_inputs(self):

        self.update_layer_properties()

        self.increment = float(
            self.increment_input.text()
        )

        return {
            "layers": self.layers,
            "water_table_depth": self.water_table_depth,
            "increment": self.increment
        }

    def update_stress_at_depth(self, stress_profile):

        import numpy as np

        depth = self.selected_depth.value()

        total_depth = stress_profile.total_depth

        # Check that selected depth is within soil profile
        if depth > total_depth:
            self.total_stress_label.setText("Outside profile")
            self.pore_pressure_label.setText("Outside profile")
            self.effective_stress_label.setText("Outside profile")

            return

        # Interpolate calculated stresses at selected depth
        total_stress = np.interp(
            depth,
            stress_profile.depth,
            stress_profile.total_stress
        )

        pore_pressure = np.interp(
            depth,
            stress_profile.depth,
            stress_profile.pore_pressure
        )

        effective_stress = np.interp(
            depth,
            stress_profile.depth,
            stress_profile.effective_stress
        )

        # Display results
        self.total_stress_label.setText(
            f"{total_stress:,.2f} psf"
        )

        self.pore_pressure_label.setText(
            f"{pore_pressure:,.2f} psf"
        )

        self.effective_stress_label.setText(
            f"{effective_stress:,.2f} psf"
        )

    # ========================================================
    # UPDATE WATER SLIDER RANGE
    # ========================================================

    def update_water_slider_range(self, total_depth):

        self.water_slider.blockSignals(True)

        self.water_slider.setRange(
            0,
            max(1, int(total_depth * 10))
        )

        self.water_slider.setValue(
            min(
                self.water_slider.value(),
                int(total_depth * 10)
            )
        )

        self.water_slider.blockSignals(False)

        self.update_water_table(
            self.water_slider.value()
        )

    def create_stress_at_depth_controls(self, main_layout):

        group = QGroupBox("Stress at Selected Depth")

        layout = QFormLayout()

        # Depth input
        self.selected_depth = QDoubleSpinBox()

        self.selected_depth.setRange(0.0, 10000.0)

        self.selected_depth.setDecimals(2)

        self.selected_depth.setSingleStep(0.5)

        self.selected_depth.setSuffix(" ft")

        self.selected_depth.setValue(0.0)

        layout.addRow(
            "Selected Depth:",
            self.selected_depth
        )

        # Total vertical stress
        self.total_stress_label = QLabel("-- psf")

        layout.addRow(
            "Total Stress (σv):",
            self.total_stress_label
        )

        # Pore water pressure
        self.pore_pressure_label = QLabel("-- psf")

        layout.addRow(
            "Pore Pressure (u):",
            self.pore_pressure_label
        )

        # Effective vertical stress
        self.effective_stress_label = QLabel("-- psf")

        layout.addRow(
            "Effective Stress (σ'v):",
            self.effective_stress_label
        )

        group.setLayout(layout)

        main_layout.addWidget(group)
