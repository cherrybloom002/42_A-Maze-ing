from enum import IntEnum


class Direction(IntEnum):
    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


class Cell:
    def __init__(
        self,
        x: int,
        y: int,
        is_entry: bool = False,
        is_exit: bool = False
    ) -> None:
        """Initialize grid coordinates, entry/exit flags, and closed walls.
        Set visited status to False and create a wall map
        for all four directions.
        """
        self.x: int = x
        self.y: int = y
        self.is_entry: bool = is_entry
        self.is_exit: bool = is_exit
        self.visited: bool = False
        self.walls: dict[Direction, bool] = {
            Direction.NORTH: True,
            Direction.EAST: True,
            Direction.SOUTH: True,
            Direction.WEST: True
        }

    def remove_wall(self, neighbor_cell: "Cell") -> None:
        """Open the shared wall between this cell and an adjacent neighbor.
        Compare x and y coordinates to determine the direction between cells.
        Update both cells' wall flags so passage is allowed in both ways.
        """
        if neighbor_cell.x > self.x:  # Il vicino e' piu' a destra (Est)
            self.walls[Direction.EAST] = False
            neighbor_cell.walls[Direction.WEST] = False
        elif neighbor_cell.x < self.x:  # Il vicino e' piu' a sinistra (Ovest)
            self.walls[Direction.WEST] = False
            neighbor_cell.walls[Direction.EAST] = False
        elif neighbor_cell.y > self.y:  # Il vicino e' piu' in basso (Sud)
            self.walls[Direction.SOUTH] = False
            neighbor_cell.walls[Direction.NORTH] = False
        elif neighbor_cell.y < self.y:  # Il vicino e' piu' in alt (Nord)
            self.walls[Direction.NORTH] = False
            neighbor_cell.walls[Direction.SOUTH] = False

    def to_hex(self) -> str:
        """Encode closed walls into a single hexadecimal character ('0'-'F').
        Sum bit values for NORTH (1), EAST (2), SOUTH (4), and WEST (8) walls.
        Return the formatted uppercase hexadecimal digit.
        """
        value: int = 0
        if self.walls[Direction.NORTH]:
            value += 1
        if self.walls[Direction.EAST]:
            value += 2
        if self.walls[Direction.SOUTH]:
            value += 4
        if self.walls[Direction.WEST]:
            value += 8
        return f"{value:X}"
