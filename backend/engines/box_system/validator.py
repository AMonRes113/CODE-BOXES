
from .models import BoxNode, LayoutBounds


def validate_bounds(
    bounds: LayoutBounds,
    minimum_size: float = 1.0
) -> list[str]:

    errors = []

    if bounds.width < minimum_size:
        errors.append("Width below minimum size.")

    if bounds.height < minimum_size:
        errors.append("Height below minimum size.")

    return errors


def validate_containment(
    parent: LayoutBounds,
    child: LayoutBounds,
    tolerance: float = 1e-6
) -> bool:

    return (
        child.x >= parent.x - tolerance
        and child.y >= parent.y - tolerance
        and child.x + child.width <= parent.x + parent.width + tolerance
        and child.y + child.height <= parent.y + parent.height + tolerance
    )


def boxes_overlap(
    a: LayoutBounds,
    b: LayoutBounds,
    tolerance: float = 1e-6
) -> bool:

    return not (
        a.x + a.width <= b.x + tolerance
        or b.x + b.width <= a.x + tolerance
        or a.y + a.height <= b.y + tolerance
        or b.y + b.height <= a.y + tolerance
    )


def validate_sibling_collisions(node: BoxNode) -> list[str]:

    errors = []

    for index, first in enumerate(node.children):
        for second in node.children[index + 1:]:
            a = LayoutBounds(
                first.geometry.x,
                first.geometry.y,
                first.geometry.width,
                first.geometry.height
            )

            b = LayoutBounds(
                second.geometry.x,
                second.geometry.y,
                second.geometry.width,
                second.geometry.height
            )

            if boxes_overlap(a, b):
                errors.append(
                    f"Collision: {first.id} overlaps {second.id}"
                )

    return errors
