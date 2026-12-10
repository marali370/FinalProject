
import numpy as np


class StressProfile:

    def __init__(self, layers, water_table_depth, increment):

        self.layers = layers

        self.water_table_depth = water_table_depth

        self.increment = increment

        self.gamma_water = 62.4  # pcf

        self.depth = None

        self.total_stress = None

        self.pore_pressure = None

        self.effective_stress = None

    @property
    def total_depth(self):

        return sum(
            layer.thickness
            for layer in self.layers
            if layer.enabled
        )

    def calculate(self):

        total_depth = self.total_depth

        if total_depth <= 0:
            raise ValueError("Soil profile depth must be positive.")

        if self.increment <= 0:
            raise ValueError("Increment must be positive.")

        # Generate depth increments
        self.depth = np.arange(
            0,
            total_depth,
            self.increment
        )

        # Include bottom of profile
        self.depth = np.append(
            self.depth,
            total_depth
        )

        self.depth = np.unique(self.depth)

        # Initialize arrays
        self.total_stress = np.zeros_like(self.depth)

        self.pore_pressure = np.zeros_like(self.depth)

        # Calculate total vertical stress
        for i, z in enumerate(self.depth):

            accumulated_stress = 0.0

            current_depth = 0.0

            for layer in self.layers:

                if not layer.enabled:
                    continue

                layer_top = current_depth

                layer_bottom = current_depth + layer.thickness

                overlap = max(
                    0.0,
                    min(z, layer_bottom) - layer_top
                )

                accumulated_stress += (
                    layer.unit_weight * overlap
                )

                current_depth = layer_bottom

                if current_depth >= z:
                    break

            self.total_stress[i] = accumulated_stress

        # Calculate pore water pressure
        water_depth = np.maximum(
            self.depth - self.water_table_depth,
            0.0
        )

        self.pore_pressure = (
            self.gamma_water * water_depth
        )

        # Calculate effective stress
        self.effective_stress = (
            self.total_stress - self.pore_pressure
        )

        return (
            self.depth,
            self.total_stress,
            self.pore_pressure,
            self.effective_stress
        )
