
from backend.engines.box_system.models import Geometry
from backend.engines.box_system.stability import (
    StabilityEngine,
    StabilityConfig
)


def test_identical_layout_has_zero_cost():

    previous = {
        "a": Geometry(0, 0, 100, 100),
        "b": Geometry(100, 0, 100, 100)
    }

    current = {
        "a": Geometry(0, 0, 100, 100),
        "b": Geometry(100, 0, 100, 100)
    }

    engine = StabilityEngine()

    assert engine.evaluate_layout(previous, current) == 0


def test_movement_is_detected():

    previous = Geometry(0, 0, 100, 100)
    current = Geometry(20, 10, 100, 100)

    engine = StabilityEngine()

    assert engine.calculate_movement(previous, current) == 30


def test_size_change_is_detected():

    previous = Geometry(0, 0, 100, 100)
    current = Geometry(0, 0, 150, 120)

    engine = StabilityEngine()

    assert engine.calculate_size_change(previous, current) == 70


def test_layout_comparison():

    previous = {
        "a": Geometry(0, 0, 100, 100),
        "b": Geometry(100, 0, 100, 100)
    }

    current = {
        "a": Geometry(0, 0, 100, 100),
        "c": Geometry(200, 0, 100, 100)
    }

    result = StabilityEngine().compare_layouts(
        previous,
        current
    )

    assert result["preserved_nodes"] == 1
    assert result["new_nodes"] == 1
    assert result["removed_nodes"] == 1


def test_stability_weights():

    engine = StabilityEngine(
        StabilityConfig(
            position_weight=2,
            size_weight=1
        )
    )

    previous = Geometry(0, 0, 100, 100)
    current = Geometry(10, 0, 120, 100)

    cost = engine.calculate_node_cost(
        previous,
        current
    )

    assert cost == 40