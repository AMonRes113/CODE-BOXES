
from .models import BoxNode


def calculate_weight(node: BoxNode) -> float:
    """
    Calculates the structural weight of a node.

    A node's weight consists of:
    - Its own base weight.
    - The accumulated weight of its children.
    """

    if node.base_weight < 0:
        raise ValueError(
            f"Negative base weight in node: {node.id}"
        )

    children_weight = sum(
        calculate_weight(child)
        for child in node.children
    )

    node.weight = node.base_weight + children_weight

    return node.weight


def calculate_tree_weights(root: BoxNode) -> float:
    """
    Calculates weights for the entire hierarchy.
    Returns the root weight.
    """

    return calculate_weight(root)
