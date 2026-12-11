
from copy import deepcopy
from dataclasses import dataclass
from math import isfinite

from .models import BoxNode, Geometry, LayoutBounds
from .distributor import GeometryDistributor, DistributionConfig
from .stability import StabilityEngine


@dataclass
class OptimizerConfig:
    stability_weight: float = 1.0
    proportionality_weight: float = 0.5
    position_tolerance: float = 1e-6
    minimum_size: float = 1.0

    def __post_init__(self):
        if self.stability_weight < 0:
            raise ValueError("stability_weight cannot be negative")

        if self.proportionality_weight < 0:
            raise ValueError(
                "proportionality_weight cannot be negative"
            )

        if self.position_tolerance < 0:
            raise ValueError(
                "position_tolerance cannot be negative"
            )

        if self.minimum_size <= 0:
            raise ValueError("minimum_size must be positive")


@dataclass
class CandidateResult:
    layout: dict[str, Geometry]
    score: float
    stability_cost: float
    proportionality_error: float
    variant: str


class LayoutOptimizer:
    """
    Evaluates alternative box distributions and selects
    the best geometrically valid candidate.

    The optimizer does not modify the original tree.
    """

    VARIANTS = ("original", "reversed", "rotated")

    def __init__(
        self,
        config: OptimizerConfig | None = None,
        distribution_config: DistributionConfig | None = None,
        stability_engine: StabilityEngine | None = None,
    ):
        self.config = config or OptimizerConfig()
        self.distribution_config = (
            distribution_config or DistributionConfig()
        )
        self.stability_engine = (
            stability_engine or StabilityEngine()
        )

        self.last_result: CandidateResult | None = None
        self.rejected_candidates: list[dict] = []

    def optimize(
        self,
        root: BoxNode,
        bounds: LayoutBounds,
        previous_layout: dict[str, Geometry] | None = None,
    ) -> dict[str, Geometry]:
        """
        Generates candidate layouts and returns the best valid one.

        previous_layout maps node IDs to their previous geometries.
        """

        if bounds.width <= 0 or bounds.height <= 0:
            raise ValueError("Layout bounds must be positive")

        previous_layout = previous_layout or {}

        self.last_result = None
        self.rejected_candidates = []

        candidates = []

        for variant in self.VARIANTS:
            candidate_root = deepcopy(root)
            self._apply_variant(candidate_root, variant)

            try:
                distributor = GeometryDistributor(
                    config=self.distribution_config
                )

                distributor.distribute(candidate_root, bounds)

                candidate_layout = self._extract_layout(
                    candidate_root
                )

                errors = self._validate_candidate(
                    candidate_root,
                    bounds,
                )

                if errors:
                    self.rejected_candidates.append({
                        "variant": variant,
                        "errors": errors,
                    })
                    continue

                stability_cost = (
                    self.stability_engine.evaluate_layout(
                        previous_layout,
                        candidate_layout,
                    )
                )

                proportionality_error = (
                    self._calculate_proportionality_error(
                        candidate_root
                    )
                )

                score = (
                    self.config.stability_weight * stability_cost
                    + self.config.proportionality_weight
                    * proportionality_error
                )

                candidates.append(
                    CandidateResult(
                        layout=candidate_layout,
                        score=score,
                        stability_cost=stability_cost,
                        proportionality_error=proportionality_error,
                        variant=variant,
                    )
                )

            except (ValueError, ArithmeticError) as error:
                self.rejected_candidates.append({
                    "variant": variant,
                    "errors": [str(error)],
                })

        if not candidates:
            raise RuntimeError(
                "No valid layout candidate could be generated"
            )

        best = min(candidates, key=lambda candidate: candidate.score)

        self.last_result = best

        return best.layout

    def _apply_variant(
        self,
        node: BoxNode,
        variant: str,
    ) -> None:
        """Changes sibling ordering to generate alternatives."""

        if variant == "reversed":
            node.children.reverse()

        elif variant == "rotated" and len(node.children) > 1:
            node.children = (
                node.children[1:] + node.children[:1]
            )

        for child in node.children:
            self._apply_variant(child, variant)

    def _extract_layout(
        self,
        root: BoxNode,
    ) -> dict[str, Geometry]:
        """Creates an ID-to-geometry map from the resulting tree."""

        layout = {}

        def visit(node: BoxNode):
            if node.id in layout:
                raise ValueError(
                    f"Duplicate node ID: {node.id}"
                )

            layout[node.id] = deepcopy(node.geometry)

            for child in node.children:
                visit(child)

        visit(root)

        return layout

    def _validate_candidate(
        self,
        root: BoxNode,
        bounds: LayoutBounds,
    ) -> list[str]:
        """Rejects invalid dimensions, containment and collisions."""

        errors = []

        root_geometry = root.geometry

        if (
            abs(root_geometry.x - bounds.x)
            > self.config.position_tolerance
            or abs(root_geometry.y - bounds.y)
            > self.config.position_tolerance
            or abs(root_geometry.width - bounds.width)
            > self.config.position_tolerance
            or abs(root_geometry.height - bounds.height)
            > self.config.position_tolerance
        ):
            errors.append("Root geometry does not match layout bounds")

        def validate_node(node: BoxNode):
            geometry = node.geometry

            values = (
                geometry.x,
                geometry.y,
                geometry.width,
                geometry.height,
            )

            if not all(isfinite(value) for value in values):
                errors.append(
                    f"Node {node.id} has non-finite geometry"
                )
                return

            if (
                geometry.width < self.config.minimum_size
                or geometry.height < self.config.minimum_size
            ):
                errors.append(
                    f"Node {node.id} is smaller than minimum size"
                )

            for child in node.children:
                if not self._contains(geometry, child.geometry):
                    errors.append(
                        f"Node {child.id} exceeds parent {node.id}"
                    )

            for index, first in enumerate(node.children):
                for second in node.children[index + 1:]:
                    if self._overlaps(
                        first.geometry,
                        second.geometry,
                    ):
                        errors.append(
                            f"Sibling collision: "
                            f"{first.id} and {second.id}"
                        )

            for child in node.children:
                validate_node(child)

        validate_node(root)

        return errors

    def _contains(
        self,
        parent: Geometry,
        child: Geometry,
    ) -> bool:
        tolerance = self.config.position_tolerance

        return (
            child.x >= parent.x - tolerance
            and child.y >= parent.y - tolerance
            and child.x + child.width
            <= parent.x + parent.width + tolerance
            and child.y + child.height
            <= parent.y + parent.height + tolerance
        )

    def _overlaps(
        self,
        first: Geometry,
        second: Geometry,
    ) -> bool:
        tolerance = self.config.position_tolerance

        return not (
            first.x + first.width
            <= second.x + tolerance
            or second.x + second.width
            <= first.x + tolerance
            or first.y + first.height
            <= second.y + tolerance
            or second.y + second.height
            <= first.y + tolerance
        )

    def _calculate_proportionality_error(
        self,
        node: BoxNode,
    ) -> float:
        """
        Measures the difference between weight ratios
        and actual area ratios among siblings.
        """

        if not node.children:
            return 0.0

        total_weight = sum(
            child.weight for child in node.children
        )

        total_area = sum(
            child.geometry.area for child in node.children
        )

        if total_weight <= 0 or total_area <= 0:
            return 0.0

        error = 0.0

        for child in node.children:
            expected_ratio = child.weight / total_weight
            actual_ratio = (
                child.geometry.area / total_area
            )

            error += abs(expected_ratio - actual_ratio)

            error += self._calculate_proportionality_error(
                child
            )

        return error
