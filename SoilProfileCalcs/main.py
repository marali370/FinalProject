
import sys

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QSplitter,
    QMessageBox,
    QFileDialog
)

from PyQt6.QtCore import Qt

from matplotlib.backends.backend_pdf import PdfPages

from stress_profile import StressProfile

from widget1_inputs import InputsWidget

from widget2_soil_profile import SoilProfileWidget

from widget3_stress_profile import StressProfileWidget


class SoilStressApp(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(
            "Soil Profile and Effective Stress Calculator"
        )

        self.resize(1600, 900)

        self.stress = None

        self.init_ui()

        self.calculate_profile()

    # ========================================================
    # INITIALIZE GUI
    # ========================================================

    def init_ui(self):

        central_widget = QWidget()

        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        # ----------------------------------------------------
        # WIDGET 1: INPUTS
        # ----------------------------------------------------

        self.inputs_widget = InputsWidget()

        # ----------------------------------------------------
        # WIDGET 2: SOIL PROFILE
        # ----------------------------------------------------

        self.soil_widget = SoilProfileWidget()

        # ----------------------------------------------------
        # WIDGET 3: STRESS PROFILE
        # ----------------------------------------------------

        self.stress_widget = StressProfileWidget()

        # ----------------------------------------------------
        # ADD WIDGETS TO MAIN WINDOW
        # ----------------------------------------------------

        splitter.addWidget(self.inputs_widget)

        splitter.addWidget(self.soil_widget)

        splitter.addWidget(self.stress_widget)

        splitter.setSizes([350, 500, 650])

        main_layout.addWidget(splitter)

        # ----------------------------------------------------
        # CONNECT BUTTONS
        # ----------------------------------------------------

        self.inputs_widget.calculate_requested.connect(
            self.calculate_profile
        )

        self.inputs_widget.export_png_requested.connect(
            self.export_png
        )

        self.inputs_widget.export_pdf_requested.connect(
            self.export_pdf
        )

    # ========================================================
    # CALCULATE STRESS PROFILE
    # ========================================================

    def calculate_profile(self):

        try:

            # Get input values
            inputs = self.inputs_widget.get_inputs()

            layers = inputs["layers"]

            water_table_depth = inputs["water_table_depth"]

            increment = inputs["increment"]

            # Active layers
            active_layers = [
                layer for layer in layers
                if layer.enabled
            ]

            if not active_layers:

                raise ValueError(
                    "At least one soil layer must be active."
                )

            if any(layer.thickness <= 0 for layer in active_layers):

                raise ValueError(
                    "Active soil layers must have positive thickness."
                )

            if increment <= 0:

                raise ValueError(
                    "Calculation increment must be positive."
                )

            # Total profile depth
            total_depth = sum(
                layer.thickness
                for layer in active_layers
            )

            # Adjust water table slider
            self.inputs_widget.update_water_slider_range(
                total_depth
            )

            water_table_depth = (
                self.inputs_widget.water_table_depth
            )

            # Create stress profile object
            self.stress = StressProfile(
                layers,
                water_table_depth,
                increment
            )

            # Perform calculations
            self.stress.calculate()

            # Update soil profile
            self.soil_widget.plot_profile(
                layers,
                water_table_depth
            )

            # Update stress profile
            self.stress_widget.plot_profile(
                self.stress,
                water_table_depth
            )

        except ValueError as error:

            QMessageBox.warning(
                self,
                "Input Error",
                str(error)
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Calculation Error",
                str(error)
            )

    # ========================================================
    # EXPORT PNG
    # ========================================================

    def export_png(self):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Profiles to PNG",
            "Soil_Stress_Profile.png",
            "PNG Files (*.png)"
        )

        if not filename:
            return

        if not filename.lower().endswith(".png"):
            filename += ".png"

        try:

            base = filename[:-4]

            # Export soil profile
            self.soil_widget.figure.savefig(
                base + "_Soil.png",
                dpi=300,
                bbox_inches="tight",
                facecolor="white"
            )

            # Export stress profile
            self.stress_widget.figure.savefig(
                base + "_Stress.png",
                dpi=300,
                bbox_inches="tight",
                facecolor="white"
            )

            QMessageBox.information(
                self,
                "Export Successful",
                "Both PNG files were exported successfully."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )

    # ========================================================
    # EXPORT PDF
    # ========================================================

    def export_pdf(self):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Profiles to PDF",
            "Soil_Stress_Profile.pdf",
            "PDF Files (*.pdf)"
        )

        if not filename:
            return

        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        try:

            # Create multipage PDF
            with PdfPages(filename) as pdf:

                # Page 1: Soil profile
                pdf.savefig(
                    self.soil_widget.figure,
                    bbox_inches="tight"
                )

                # Page 2: Stress profile
                pdf.savefig(
                    self.stress_widget.figure,
                    bbox_inches="tight"
                )

            QMessageBox.information(
                self,
                "Export Successful",
                f"PDF exported successfully:\n{filename}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    window = SoilStressApp()

    window.show()

    sys.exit(app.exec())
