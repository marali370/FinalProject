
from PyQt6.QtWidgets import QWidget, QVBoxLayout

from matplotlib.figure import Figure

from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg
)

import numpy as np


class StressProfileWidget(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.figure = Figure(figsize=(5, 7), dpi=100)

        self.canvas = FigureCanvasQTAgg(self.figure)

        self.ax = self.figure.add_subplot(111)

        layout = QVBoxLayout(self)

        layout.addWidget(self.canvas)

    # ========================================================
    # PLOT STRESS PROFILE
    # ========================================================

    def plot_profile(self, stress_profile, water_table_depth):

        ax = self.ax

        ax.clear()

        depth = stress_profile.depth

        total = stress_profile.total_stress

        pore = stress_profile.pore_pressure

        effective = stress_profile.effective_stress

        # Effective stress - RED
        ax.plot(
            effective,
            depth,
            color="red",
            linewidth=2.5,
            label="Effective Stress (σ'v)"
        )

        # Pore water pressure - BLUE
        ax.plot(
            pore,
            depth,
            color="blue",
            linewidth=2,
            label="Pore Water Pressure (u)"
        )

        # Total stress - ORANGE
        ax.plot(
            total,
            depth,
            color="orange",
            linewidth=2,
            label="Total Stress (σv)"
        )

        # Water table
        ax.axhline(
            water_table_depth,
            color="blue",
            linestyle="--",
            linewidth=1.5,
            label="Water Table"
        )

        ax.set_xlabel(
            "Stress (psf)"
        )

        ax.set_ylabel(
            "Depth (ft)"
        )

        ax.set_title(
            "Vertical Stress Profile",
            fontweight="bold"
        )

        ax.set_ylim(
            stress_profile.total_depth,
            0
        )

        # ax.set_yticks(
        #     np.linspace(0, stress_profile.total_depth, 10)
        # )

        ax.set_xlim(left=0)

        ax.grid(
            True,
            linestyle=":",
            alpha=0.5
        )

        ax.legend(
            loc="best",
            fontsize=8
        )

        self.figure.tight_layout()

        self.canvas.draw()
