
from dataclasses import dataclass


@dataclass
class GridSystem:
    base_unit: float = 16.0
    levels: int = 5

    def __post_init__(self):
        if self.base_unit <= 0:
            raise ValueError("Base unit must be positive.")

        if self.levels <= 0:
            raise ValueError("Grid levels must be positive.")

    def get_unit(self, level: int) -> float:
        if level < 0:
            raise ValueError("Grid level cannot be negative.")

        return self.base_unit / (2 ** level)

    def snap(self, value: float, level: int) -> float:
        unit = self.get_unit(level)
        return round(value / unit) * unit

    def snap_geometry(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        level: int
    ) -> tuple[float, float, float, float]:

        return (
            self.snap(x, level),
            self.snap(y, level),
            self.snap(width, level),
            self.snap(height, level)
        )
