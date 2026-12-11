
import pytest

from backend.engines.box_system.models import (
    BoxNode,
    NodeType,
    LayoutBounds,
)
from backend.engines.box_system.layout_optimizer import (
    LayoutOptimizer,
    OptimizerConfig,
)


@pytest.fixture
def sample_tree():
    root = BoxNode("root", "project", NodeType.PROJECT)

    backend = BoxNode(
        "backend", "backend", NodeType.FOLDER
    )
    frontend = BoxNode(
        "frontend", "frontend", NodeType.FOLDER
    )

    backend.add_child(
        BoxNode("api", "api.py", NodeType.FILE)
    )
    backend.add_child(
        BoxNode("engine", "engine.py", NodeType.FILE)
    )

    frontend.add_child(
        BoxNode("app", "app.js", NodeType.FILE)
    )

    root.add_child(backend)
    root.add_child(frontend)

    return root


@pytest.fixture
def bounds():
    return LayoutBounds(
        x=0,
        y=0,
        width=1200,
        height=800,
    )


def test_optimizer_returns_layout(sample_tree, bounds):
    optimizer = LayoutOptimizer()

    result = optimizer.optimize(sample_tree, bounds)

    assert isinstance(result, dict)
    assert "root" in result
    assert "backend" in result
    assert "frontend" in result


def test_optimizer_preserves_original_tree(sample_tree, bounds):
    original_children = [
        child.id for child in sample_tree.children
    ]

    optimizer = LayoutOptimizer()
    optimizer.optimize(sample_tree, bounds)

    assert [
        child.id for child in sample_tree.children
    ] == original_children


def test_optimizer_generates_candidate(sample_tree, bounds):
    optimizer = LayoutOptimizer()

    optimizer.optimize(sample_tree, bounds)

    assert optimizer.last_result is not None
    assert optimizer.last_result.variant in (
        "original",
        "reversed",
        "rotated",
    )


def test_optimizer_returns_finite_score(sample_tree, bounds):
    optimizer = LayoutOptimizer()

    optimizer.optimize(sample_tree, bounds)

    assert optimizer.last_result is not None
    assert optimizer.last_result.score >= 0


def test_optimizer_rejects_invalid_bounds(sample_tree):
    optimizer = LayoutOptimizer()

    invalid_bounds = LayoutBounds(
        x=0,
        y=0,
        width=0,
        height=800,
    )

    with pytest.raises(ValueError):
        optimizer.optimize(sample_tree, invalid_bounds)


def test_optimizer_reports_candidate_rejections(
    sample_tree,
    bounds,
):
    optimizer = LayoutOptimizer()

    optimizer.optimize(sample_tree, bounds)

    assert isinstance(optimizer.rejected_candidates, list)
