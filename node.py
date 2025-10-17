from dataclasses import dataclass
from typing import Tuple, Optional


@dataclass
class TreeNode:
    coord: Tuple[int, int]
    g: float = 0.0
    f: float = 0.0
    parent: Optional['TreeNode'] = None

    def __lt__(self, other):
        return self.f < other.f
