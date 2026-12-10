from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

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

        self.inputs_widget.export_excel_requested.connect(
            self.export_excel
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

            # Update stress results at selected depth
            self.inputs_widget.update_stress_at_depth(
                self.stress
            )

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

    # ========================================================
    # EXPORT EXCEL
    # ========================================================

    def export_excel(self):

        if self.stress is None:
            QMessageBox.warning(
                self,
                "Export Error",
                "Please calculate the soil profile before exporting."
            )
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Soil and Stress Data",
            "Soil_Stress_Results.xlsx",
            "Excel Files (*.xlsx)"
        )

        if not filename:
            return

        if not filename.lower().endswith(".xlsx"):
            filename += ".xlsx"

        try:

            # Create workbook
            workbook = Workbook()

            # Formatting
            header_fill = PatternFill(
                start_color="1F4E78",
                end_color="1F4E78",
                fill_type="solid"
            )

            header_font = Font(
                bold=True,
                color="FFFFFF"
            )

            # ====================================================
            # SHEET 1: LAYER INFORMATION
            # ====================================================

            ws_layers = workbook.active

            ws_layers.title = "Layer Information"

            ws_layers.append([
                "Layer",
                "Name",
                "Active",
                "Thickness (ft)",
                "Unit Weight (pcf)"
            ])

            for cell in ws_layers[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center")

            for i, layer in enumerate(self.inputs_widget.layers):
                ws_layers.append([
                    i + 1,
                    layer.name,
                    "Yes" if layer.enabled else "No",
                    layer.thickness,
                    layer.unit_weight
                ])

            ws_layers.freeze_panes = "A2"

            # Column widths
            ws_layers.column_dimensions["A"].width = 12
            ws_layers.column_dimensions["B"].width = 22
            ws_layers.column_dimensions["C"].width = 12
            ws_layers.column_dimensions["D"].width = 20
            ws_layers.column_dimensions["E"].width = 24

            # ====================================================
            # SHEET 2: STRESS PROFILE
            # ====================================================

            ws_stress = workbook.create_sheet(
                "Stress Profile"
            )

            ws_stress.append([
                "Depth (ft)",
                "Total Stress (psf)",
                "Pore Pressure (psf)",
                "Effective Stress (psf)"
            ])

            for cell in ws_stress[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center")

            # Export calculated stress values
            for i in range(len(self.stress.depth)):
                ws_stress.append([
                    float(self.stress.depth[i]),
                    float(self.stress.total_stress[i]),
                    float(self.stress.pore_pressure[i]),
                    float(self.stress.effective_stress[i])
                ])

            ws_stress.freeze_panes = "A2"

            ws_stress.column_dimensions["A"].width = 18
            ws_stress.column_dimensions["B"].width = 25
            ws_stress.column_dimensions["C"].width = 25
            ws_stress.column_dimensions["D"].width = 28

            # ====================================================
            # SHEET 3: STRESS AT SELECTED DEPTH
            # ====================================================

            import numpy as np

            ws_selected = workbook.create_sheet(
                "Selected Depth"
            )

            ws_selected.append([
                "Parameter",
                "Value",
                "Units"
            ])

            for cell in ws_selected[1]:
                cell.fill = header_fill
                cell.font = header_font

            selected_depth = (
                self.inputs_widget.selected_depth.value()
            )

            total_depth = self.stress.total_depth

            ws_selected.append([
                "Selected Depth",
                selected_depth,
                "ft"
            ])

            if selected_depth <= total_depth:

                total_stress = np.interp(
                    selected_depth,
                    self.stress.depth,
                    self.stress.total_stress
                )

                pore_pressure = np.interp(
                    selected_depth,
                    self.stress.depth,
                    self.stress.pore_pressure
                )

                effective_stress = np.interp(
                    selected_depth,
                    self.stress.depth,
                    self.stress.effective_stress
                )

                ws_selected.append([
                    "Total Vertical Stress",
                    float(total_stress),
                    "psf"
                ])

                ws_selected.append([
                    "Pore Water Pressure",
                    float(pore_pressure),
                    "psf"
                ])

                ws_selected.append([
                    "Effective Vertical Stress",
                    float(effective_stress),
                    "psf"
                ])

            else:

                ws_selected.append([
                    "Stress Results",
                    "Outside Soil Profile",
                    ""
                ])

            ws_selected.column_dimensions["A"].width = 30
            ws_selected.column_dimensions["B"].width = 25
            ws_selected.column_dimensions["C"].width = 15

            # ====================================================
            # ADD PROFILE INFORMATION
            # ====================================================

            ws_layers.append([])
            ws_layers.append([
                "Water Table Depth (ft)",
                self.inputs_widget.water_table_depth
            ])

            ws_layers.append([
                "Calculation Increment (ft)",
                self.stress.increment
            ])

            # ====================================================
            # SAVE WORKBOOK
            # ====================================================

            workbook.save(filename)

            QMessageBox.information(
                self,
                "Export Successful",
                f"Excel workbook exported successfully:\n{filename}"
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
