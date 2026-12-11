
from dataclasses import dataclass

from .models import BoxNode, Geometry, LayoutBounds
from .grid import GridSystem
from .weights import calculate_tree_weights


@dataclass
class DistributionConfig:
    gap: float = 8.0
    padding: float = 12.0
    minimum_size: float = 24.0


class GeometryDistributor:
    """
    Recursive rectangular layout engine.

    Children are distributed proportionally to their
    structural weights.

    Coordinates are absolute within the project board.
    """

    def __init__(
        self,
        grid: GridSystem | None = None,
        config: DistributionConfig | None = None
    ):
        self.grid = grid or GridSystem()
        self.config = config or DistributionConfig()

        if self.config.gap < 0:
            raise ValueError("Gap cannot be negative.")

        if self.config.padding < 0:
            raise ValueError("Padding cannot be negative.")

        if self.config.minimum_size <= 0:
            raise ValueError("Minimum size must be positive.")

        self.layout: dict[str, Geometry] = {}

    def distribute(
        self,
        root: BoxNode,
        bounds: LayoutBounds
    ) -> dict[str, Geometry]:

        if bounds.width <= 0 or bounds.height <= 0:
            raise ValueError("Board dimensions must be positive.")

        calculate_tree_weights(root)

        self.layout = {}

        root.geometry = Geometry(
            x=bounds.x,
            y=bounds.y,
            width=bounds.width,
            height=bounds.height,
            grid_level=0
        )

        self.layout[root.id] = root.geometry

        if root.children:
            inner_bounds = self._inset_bounds(bounds)

            self._distribute_group(
                nodes=root.children,
                bounds=inner_bounds,
                level=1
            )

        return dict(self.layout)

    def _inset_bounds(
        self,
        bounds: LayoutBounds
    ) -> LayoutBounds:

        padding = self.config.padding

        inner = LayoutBounds(
            x=bounds.x + padding,
            y=bounds.y + padding,
            width=bounds.width - 2 * padding,
            height=bounds.height - 2 * padding
        )

        if (
            inner.width < self.config.minimum_size
            or inner.height < self.config.minimum_size
        ):
            raise ValueError(
                "Container is too small for its padding."
            )

        return inner

    def _split_groups(
        self,
        nodes: list[BoxNode]
    ) -> tuple[list[BoxNode], list[BoxNode]]:

        if len(nodes) < 2:
            raise ValueError("At least two nodes are required.")

        total_weight = sum(node.weight for node in nodes)

        if total_weight <= 0:
            midpoint = len(nodes) // 2
            return nodes[:midpoint], nodes[midpoint:]

        best_index = 1
        accumulated = 0.0
        best_difference = float("inf")

        for index in range(1, len(nodes)):
            accumulated += nodes[index - 1].weight

            difference = abs(
                accumulated - (total_weight - accumulated)
            )

            if difference < best_difference:
                best_difference = difference
                best_index = index

        return nodes[:best_index], nodes[best_index:]

    def _distribute_group(
        self,
        nodes: list[BoxNode],
        bounds: LayoutBounds,
        level: int
    ) -> None:

        if not nodes:
            return

        if len(nodes) == 1:
            self._place_node(nodes[0], bounds, level)
            return

        first_group, second_group = self._split_groups(nodes)

        total_weight = sum(node.weight for node in nodes)
        first_weight = sum(node.weight for node in first_group)

        ratio = (
            first_weight / total_weight
            if total_weight > 0
            else len(first_group) / len(nodes)
        )

        horizontal = bounds.width >= bounds.height

        gap = self.config.gap
        minimum = self.config.minimum_size

        if horizontal:
            available = bounds.width - gap

            if available < 2 * minimum:
                raise ValueError(
                    "Insufficient width to distribute boxes."
                )

            desired = available * ratio

            cut = self.grid.snap(
                bounds.x + desired,
                level
            )

            cut = max(
                bounds.x + minimum,
                min(cut, bounds.x + bounds.width - gap - minimum)
            )

            first_bounds = LayoutBounds(
                bounds.x,
                bounds.y,
                cut - bounds.x - gap / 2,
                bounds.height
            )

            second_bounds = LayoutBounds(
                cut + gap / 2,
                bounds.y,
                bounds.x + bounds.width - cut - gap / 2,
                bounds.height
            )

        else:
            available = bounds.height - gap

            if available < 2 * minimum:
                raise ValueError(
                    "Insufficient height to distribute boxes."
                )

            desired = available * ratio

            cut = self.grid.snap(
                bounds.y + desired,
                level
            )

            cut = max(
                bounds.y + minimum,
                min(cut, bounds.y + bounds.height - gap - minimum)
            )

            first_bounds = LayoutBounds(
                bounds.x,
                bounds.y,
                bounds.width,
                cut - bounds.y - gap / 2
            )

            second_bounds = LayoutBounds(
                bounds.x,
                cut + gap / 2,
                bounds.width,
                bounds.y + bounds.height - cut - gap / 2
            )

        self._distribute_group(
            first_group,
            first_bounds,
            level
        )

        self._distribute_group(
            second_group,
            second_bounds,
            level
        )

    def _place_node(
        self,
        node: BoxNode,
        bounds: LayoutBounds,
        level: int
    ) -> None:

        if node.id in self.layout:
            raise ValueError(
                f"Duplicate node ID: {node.id}"
            )

        if (
            bounds.width < self.config.minimum_size
            or bounds.height < self.config.minimum_size
        ):
            raise ValueError(
                f"Node {node.id} is smaller than the minimum size."
            )

        node.geometry = Geometry(
            x=bounds.x,
            y=bounds.y,
            width=bounds.width,
            height=bounds.height,
            grid_level=level
        )

        self.layout[node.id] = node.geometry

        if node.children:
            inner_bounds = self._inset_bounds(bounds)

            self._distribute_group(
                nodes=node.children,
                bounds=inner_bounds,
                level=level + 1
            )


def distribute_layout(
    root: BoxNode,
    bounds: LayoutBounds,
    grid: GridSystem | None = None,
    config: DistributionConfig | None = None
) -> dict[str, Geometry]:
    """
    Convenience function for generating a complete layout.
    """

    distributor = GeometryDistributor(grid, config)

    return distributor.distribute(root, bounds)
