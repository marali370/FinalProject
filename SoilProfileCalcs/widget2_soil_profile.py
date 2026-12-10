
from PyQt6.QtWidgets import QWidget, QVBoxLayout

from matplotlib.figure import Figure

from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg
)

from matplotlib.patches import Rectangle, Patch

from matplotlib.lines import Line2D

import numpy as np


class SoilProfileWidget(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.figure = Figure(figsize=(4, 7), dpi=100)

        self.canvas = FigureCanvasQTAgg(self.figure)

        self.ax = self.figure.add_subplot(111)

        layout = QVBoxLayout(self)

        layout.addWidget(self.canvas)

    # ========================================================
    # PLOT SOIL PROFILE
    # ========================================================

    def plot_profile(self, layers, water_table_depth):

        ax = self.ax

        ax.clear()

        colors = [
            "#E6B566",
            "#A9A9A9",
            "#E8D08A",
            "#C2A17A",
            "#D2B48C",
            "#A8C5A0",
            "#B7A6C9",
            "#D98F78"
        ]

        current_depth = 0.0

        legend_elements = []

        active_index = 0

        for i, layer in enumerate(layers):

            if not layer.enabled:
                continue

            top = current_depth

            bottom = top + layer.thickness

            color = colors[
                active_index % len(colors)
            ]

            active_index += 1

            rectangle = Rectangle(
                (0, top),
                1,
                layer.thickness,
                facecolor=color,
                edgecolor="black",
                linewidth=1.2
            )

            ax.add_patch(rectangle)

            center_depth = (top + bottom) / 2

            layer_text = (
                # f"Layer {i}\n"
                f"{layer.name}\n"
                f"t: {layer.thickness:.2f} ft\n"
                f"γ: {layer.unit_weight:.2f} pcf"
            )

            ax.text(
                0.5,
                center_depth,
                layer_text,
                ha="center",
                va="center",
                fontsize=9,
                fontweight="bold"
            )

            # legend_elements.append(
            #     Patch(
            #         facecolor=color,
            #         edgecolor="black",
            #         label=layer.name
            #     )
            # )

            current_depth = bottom

        total_depth = current_depth

        if total_depth <= 0:
            return

        # Water table
        ax.axhline(
            water_table_depth,
            color="blue",
            linestyle="--",
            linewidth=2
        )

        legend_elements.append(
            Line2D(
                [0], [0],
                color="blue",
                linestyle="--",
                linewidth=2,
                label="Water Table"
            )
        )

        ax.set_xlim(0, 1)

        ax.set_ylim(total_depth, 0)

        ax.set_xticks([])

        ax.set_ylabel("Depth (ft)")

        ax.set_title(
            "Soil Profile",
            fontweight="bold"
        )

        # ax.set_yticks(
        #     np.linspace(0, total_depth, 10)
        # )

        ax.grid(
            axis="y",
            linestyle=":",
            alpha=0.5
        )

        # Legend
        # legend_elements.extend([
        #     Patch(
        #         facecolor="none",
        #         edgecolor="none",
        #         label="t = Thickness (ft)"
        #     ),
        #     Patch(
        #         facecolor="none",
        #         edgecolor="none",
        #         label="γ = Unit Weight (pcf)"
        #     )
        # ])

        ax.legend(
            handles=legend_elements,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.10),
            fontsize=8
        )

        self.figure.tight_layout()

        self.canvas.draw()
