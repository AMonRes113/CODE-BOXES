
from backend.engines.box_system.models import (
    BoxNode,
    NodeType,
    LayoutBounds
)

from backend.engines.box_system.distributor import (
    GeometryDistributor,
    DistributionConfig
)

from backend.engines.box_system.validator import (
    validate_containment,
    validate_sibling_collisions
)


def create_test_project():

    project = BoxNode(
        "root",
        "CODE BOXES",
        NodeType.PROJECT
    )

    backend = BoxNode(
        "backend",
        "backend",
        NodeType.FOLDER
    )

    frontend = BoxNode(
        "frontend",
        "frontend",
        NodeType.FOLDER
    )

    scanner = BoxNode(
        "scanner",
        "scanner.py",
        NodeType.FILE
    )

    parser = BoxNode(
        "parser",
        "parser.py",
        NodeType.FILE
    )

    scan_function = BoxNode(
        "scan_function",
        "scan_project",
        NodeType.FUNCTION
    )

    find_function = BoxNode(
        "find_function",
        "find_files",
        NodeType.FUNCTION
    )

    project.add_child(backend)
    project.add_child(frontend)

    backend.add_child(scanner)
    backend.add_child(parser)

    scanner.add_child(scan_function)
    scanner.add_child(find_function)

    return project


def test_distribution_creates_all_geometries():

    project = create_test_project()

    distributor = GeometryDistributor()

    layout = distributor.distribute(
        project,
        LayoutBounds(0, 0, 1000, 800)
    )

    expected_ids = {
        "root",
        "backend",
        "frontend",
        "scanner",
        "parser",
        "scan_function",
        "find_function"
    }

    assert set(layout.keys()) == expected_ids


def test_all_boxes_have_positive_dimensions():

    project = create_test_project()

    layout = GeometryDistributor().distribute(
        project,
        LayoutBounds(0, 0, 1000, 800)
    )

    for geometry in layout.values():
        assert geometry.width > 0
        assert geometry.height > 0


def test_children_stay_inside_parent():

    project = create_test_project()

    GeometryDistributor().distribute(
        project,
        LayoutBounds(0, 0, 1000, 800)
    )

    for parent in project.get_descendants():
        parent_bounds = LayoutBounds(
            parent.geometry.x,
            parent.geometry.y,
            parent.geometry.width,
            parent.geometry.height
        )

        for child in parent.children:
            child_bounds = LayoutBounds(
                child.geometry.x,
                child.geometry.y,
                child.geometry.width,
                child.geometry.height
            )

            assert validate_containment(
                parent_bounds,
                child_bounds
            )


def test_siblings_do_not_overlap():

    project = create_test_project()

    GeometryDistributor().distribute(
        project,
        LayoutBounds(0, 0, 1000, 800)
    )

    for node in [project] + project.get_descendants():
        errors = validate_sibling_collisions(node)
        assert errors == []


def test_nested_functions_receive_geometry():

    project = create_test_project()

    layout = GeometryDistributor().distribute(
        project,
        LayoutBounds(0, 0, 1000, 800)
    )

    assert "scan_function" in layout
    assert "find_function" in layout

    assert layout["scan_function"].grid_level == 3
    assert layout["find_function"].grid_level == 3


def test_custom_distribution_configuration():

    project = create_test_project()

    config = DistributionConfig(
        gap=12,
        padding=20,
        minimum_size=16
    )

    layout = GeometryDistributor(
        config=config
    ).distribute(
        project,
        LayoutBounds(0, 0, 1200, 900)
    )

    assert len(layout) == 7
