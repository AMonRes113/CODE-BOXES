
from backend.engines.box_system.models import (
    BoxNode,
    NodeType
)

from backend.engines.box_system.weights import (
    calculate_tree_weights
)

from backend.engines.box_system.grid import GridSystem

from backend.engines.box_system.validator import (
    boxes_overlap,
    validate_containment
)

from backend.engines.box_system.models import LayoutBounds


def test_structural_weights():

    project = BoxNode("root", "Project", NodeType.PROJECT)

    backend = BoxNode("backend", "Backend", NodeType.FOLDER)

    scanner = BoxNode("scanner", "scanner.py", NodeType.FILE)

    scan_function = BoxNode(
        "scan",
        "scan_project",
        NodeType.FUNCTION
    )

    find_function = BoxNode(
        "find",
        "find_files",
        NodeType.FUNCTION
    )

    project.add_child(backend)
    backend.add_child(scanner)
    scanner.add_child(scan_function)
    scanner.add_child(find_function)

    total = calculate_tree_weights(project)

    assert scanner.weight == 3
    assert backend.weight == 4
    assert total == 5


def test_multilevel_grid():

    grid = GridSystem(base_unit=16, levels=5)

    assert grid.get_unit(0) == 16
    assert grid.get_unit(1) == 8
    assert grid.get_unit(2) == 4
    assert grid.get_unit(3) == 2
    assert grid.get_unit(4) == 1


def test_containment():

    parent = LayoutBounds(0, 0, 100, 100)
    child = LayoutBounds(10, 10, 30, 30)

    assert validate_containment(parent, child)


def test_collision():

    first = LayoutBounds(0, 0, 50, 50)
    second = LayoutBounds(25, 25, 50, 50)

    assert boxes_overlap(first, second)
