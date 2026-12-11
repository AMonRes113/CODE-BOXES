
from dataclasses import dataclass
from .models import Geometry


@dataclass
class StabilityConfig:
    position_weight: float = 1.0
    size_weight: float = 0.5
    new_node_penalty: float = 0.0


class StabilityEngine:

    def __init__(
        self,
        config: StabilityConfig | None = None
    ):
        self.config = config or StabilityConfig()

    def calculate_movement(
        self,
        previous: Geometry,
        current: Geometry
    ) -> float:

        return (
            abs(previous.x - current.x)
            + abs(previous.y - current.y)
        )

    def calculate_size_change(
        self,
        previous: Geometry,
        current: Geometry
    ) -> float:

        return (
            abs(previous.width - current.width)
            + abs(previous.height - current.height)
        )

    def calculate_node_cost(
        self,
        previous: Geometry,
        current: Geometry
    ) -> float:

        movement = self.calculate_movement(
            previous,
            current
        )

        size_change = self.calculate_size_change(
            previous,
            current
        )

        return (
            movement * self.config.position_weight
            + size_change * self.config.size_weight
        )

    def evaluate_layout(
        self,
        previous_layout: dict[str, Geometry],
        current_layout: dict[str, Geometry]
    ) -> float:

        total_cost = 0.0

        for node_id, current in current_layout.items():

            previous = previous_layout.get(node_id)

            if previous is None:
                total_cost += self.config.new_node_penalty
                continue

            total_cost += self.calculate_node_cost(
                previous,
                current
            )

        return total_cost

    def compare_layouts(
        self,
        previous_layout: dict[str, Geometry],
        current_layout: dict[str, Geometry]
    ) -> dict:

        return {
            "movement_cost": self.evaluate_layout(
                previous_layout,
                current_layout
            ),
            "preserved_nodes": len(
                set(previous_layout) & set(current_layout)
            ),
            "new_nodes": len(
                set(current_layout) - set(previous_layout)
            ),
            "removed_nodes": len(
                set(previous_layout) - set(current_layout)
            )
        }
