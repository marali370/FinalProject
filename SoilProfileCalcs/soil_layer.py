from dataclasses import dataclass


@dataclass
class SoilLayer:

    name: str = "Soil"

    unit_weight: float = 120.0  # pcf

    thickness: float = 10.0    # ft

    enabled: bool = True