
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class NodeType(str, Enum):
    PROJECT = "project"
    FOLDER = "folder"
    FILE = "file"
    CLASS = "class"
    FUNCTION = "function"
    METHOD = "method"


@dataclass
class Geometry:
    x: float = 0
    y: float = 0
    width: float = 0
    height: float = 0
    grid_level: int = 0

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height


@dataclass
class BoxNode:
    id: str
    name: str
    node_type: NodeType
    parent_id: Optional[str] = None

    base_weight: float = 1.0
    weight: float = 0.0

    geometry: Geometry = field(default_factory=Geometry)
    children: list["BoxNode"] = field(default_factory=list)

    def add_child(self, child: "BoxNode") -> None:
        if child.id == self.id:
            raise ValueError("A box cannot contain itself.")

        if any(existing.id == child.id for existing in self.children):
            raise ValueError(f"Duplicate child ID: {child.id}")

        child.parent_id = self.id
        self.children.append(child)

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def get_descendants(self) -> list["BoxNode"]:
        descendants = []

        for child in self.children:
            descendants.append(child)
            descendants.extend(child.get_descendants())

        return descendants


@dataclass
class LayoutBounds:
    x: float
    y: float
    width: float
    height: float

    @property
    def area(self) -> float:
        return self.width * self.height
