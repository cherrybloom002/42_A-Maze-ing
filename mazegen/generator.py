from mazegen.cell import Cell, Direction
import random
from collections import deque


class MazeGenerator:
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        seed: int | None = None,
    ) -> None:
        """Initialize dimensions, entry, exit, and a seeded random generator.
        Prepare an empty grid and the set of cells blocked by the '42' pattern.
        Populate the grid and apply the pattern before maze generation.
        """
        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit: tuple[int, int] = exit
        self.seed: int | None = seed
        self._rng: random.Random = random.Random(seed)
        self.grid: list[list[Cell]] = []
        self._blocked: set[tuple[int, int]] = set()

        self._initialize_grid()
        self._apply_42_pattern()

    def _initialize_grid(self) -> None:
        """Build the 2D grid of Cell objects across width and height.
        Mark the cells matching the configured entry and exit coordinates.
        Store the resulting rows in self.grid.
        """
        for y in range(self.height):
            row: list[Cell] = []
            for x in range(self.width):
                is_entry = (x, y) == self.entry
                is_exit = (x, y) == self.exit

                cell = Cell(x, y, is_entry=is_entry, is_exit=is_exit)
                row.append(cell)
            self.grid.append(row)

    def _get_42_coords(self) -> set[tuple[int, int]]:
        """Compute the grid coordinates for the centered '42' mask.
        Require at least a 9x7 grid so a border remains around the pattern.
        Return blocked cell coordinates, or an empty set if too small.
        """
        # Il pattern "42" e' largo 7 e alto 5.
        # Serve almeno un bordo libero intorno (quindi minimo 9x7).
        if self.width < 9 or self.height < 7:
            print("Warning: grid too small for the '42' pattern.")
            return set()

        # Maschera 7x5 del numero "42" (1 = cella isolata)
        pattern: list[str] = [
            "1010111",
            "1010001",
            "1110111",
            "0010100",
            "0010111",
        ]

        offset_x: int = (self.width - 7) // 2
        offset_y: int = (self.height - 5) // 2

        coords: set[tuple[int, int]] = set()
        for r, row_str in enumerate(pattern):
            for c, char in enumerate(row_str):
                if char == "1":
                    coords.add((offset_x + c, offset_y + r))
        return coords

    def _apply_42_pattern(self) -> None:
        """Store '42' pattern coordinates as blocked and mark them visited.
        Raise ValueError if entry or exit falls inside the blocked pattern.
        """
        self._blocked = self._get_42_coords()
        self.pattern_42: set[tuple[int, int]] = set(self._blocked)
        if self.entry in self._blocked or self.exit in self._blocked:
            raise ValueError(
                "ENTRY or EXIT cannot be inside the '42' pattern."
            )

        for x, y in self._blocked:
            self.grid[y][x].visited = True

    def _get_valid_neighbors(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return unvisited cardinal neighbors of cell (x, y).
        Filter out any coordinates outside the grid boundaries.
        """
        neighbors: list[tuple[int, int]] = []
        directions: list[tuple[int, int]] = [
            (0, -1),  # North
            (1, 0),   # East
            (0, 1),   # South
            (-1, 0)   # West
        ]

        for dx, dy in directions:
            neighbor_x: int = x + dx
            neighbor_y: int = y + dy
            if 0 <= neighbor_x < self.width and 0 <= neighbor_y < self.height:
                if not self.grid[neighbor_y][neighbor_x].visited:
                    neighbors.append((neighbor_x, neighbor_y))
        return neighbors

    def generate(
        self,
        start_x: int = 0,
        start_y: int = 0,
        perfect: bool = True,
    ) -> None:
        """Generate the maze using an iterative recursive backtracker.
        Carve walls between adjacent cells starting from (start_x, start_y).
        When perfect is False, add loops and remove dead ends.
        """
        if (start_x, start_y) in self._blocked:
            raise ValueError("Generation start cannot be inside '42' pattern.")

        start_cell: Cell = self.grid[start_y][start_x]
        start_cell.visited = True
        stack: list[Cell] = [start_cell]

        while stack:
            current_cell: Cell = stack[-1]
            valid_neighbors: list[tuple[int, int]] = self._get_valid_neighbors(
                current_cell.x, current_cell.y
            )

            if valid_neighbors:
                chosen_coords: tuple[int, int] = self._rng.choice(
                    valid_neighbors
                )
                next_x: int = chosen_coords[0]
                next_y: int = chosen_coords[1]
                neighbor_cell: Cell = self.grid[next_y][next_x]

                current_cell.remove_wall(neighbor_cell)
                neighbor_cell.visited = True
                stack.append(neighbor_cell)
            else:
                stack.pop()

        if not perfect:
            self._make_imperfect()
            self._remove_dead_ends()

    def _creates_open_area(self, x: int, y: int) -> bool:
        """Check whether a 3x3 open area exists around cell (x, y).
        Inspect internal EAST and SOUTH walls inside overlapping 3x3 blocks.
        Return True if a forbidden 3x3 open space is found, else False.
        """
        for start_y in range(max(0, y - 2), min(self.height - 2, y + 1)):
            for start_x in range(max(0, x - 2), min(self.width - 2, x + 1)):
                all_open: bool = True
                for dy in range(3):
                    for dx in range(3):
                        cell: Cell = self.grid[start_y + dy][start_x + dx]
                        if (dx < 2 and cell.walls[Direction.EAST]) or (
                            dy < 2 and cell.walls[Direction.SOUTH]
                        ):
                            all_open = False
                            break
                    if not all_open:
                        break
                if all_open:
                    return True
        return False

    def _make_imperfect(self) -> None:
        """Open extra random walls to introduce loops into the maze.
        Skip blocked cells and revert openings that create a 3x3 open area.
        """
        extra_openings: int = max(1, (self.width * self.height) // 10)
        attempts: int = 0
        opened: int = 0

        while opened < extra_openings and attempts < extra_openings * 10:
            attempts += 1
            x: int = self._rng.randint(0, self.width - 2)
            y: int = self._rng.randint(0, self.height - 2)
            if (x, y) in self._blocked:
                continue

            if self._rng.choice([True, False]):
                nx, ny = x + 1, y
                wall_dir: Direction = Direction.EAST
            else:
                nx, ny = x, y + 1
                wall_dir = Direction.SOUTH

            if (nx, ny) in self._blocked:
                continue

            cell: Cell = self.grid[y][x]
            neighbor: Cell = self.grid[ny][nx]
            if cell.walls[wall_dir]:
                cell.remove_wall(neighbor)
                if self._creates_open_area(x, y):
                    cell.walls[wall_dir] = True
                    opposite: Direction = (
                        Direction.WEST
                        if wall_dir == Direction.EAST
                        else Direction.NORTH
                    )
                    neighbor.walls[opposite] = True
                else:
                    opened += 1

    def _remove_dead_ends(self) -> None:
        """Eliminate dead ends by opening walls on cells with fewer than two exits.
        First try openings that keep the 3x3 open-area constraint intact.
        Run a final pass on remaining dead ends so none are left behind.
        """
        moves: list[tuple[int, int, Direction, Direction]] = [
            (0, -1, Direction.NORTH, Direction.SOUTH),
            (1, 0, Direction.EAST, Direction.WEST),
            (0, 1, Direction.SOUTH, Direction.NORTH),
            (-1, 0, Direction.WEST, Direction.EAST),
        ]

        changed: bool = True
        while changed:
            changed = False
            for y in range(self.height):
                for x in range(self.width):
                    if (x, y) in self._blocked:
                        continue

                    cell: Cell = self.grid[y][x]
                    open_walls: int = sum(
                        1 for closed in cell.walls.values() if not closed
                    )
                    if open_walls >= 2:
                        continue

                    candidates: list[
                        tuple[int, int, Direction, Direction]
                    ] = []
                    for dx, dy, dir_cell, dir_neighbor in moves:
                        nx: int = x + dx
                        ny: int = y + dy
                        if (
                            0 <= nx < self.width
                            and 0 <= ny < self.height
                            and (nx, ny) not in self._blocked
                            and cell.walls[dir_cell]
                        ):
                            candidates.append((nx, ny, dir_cell, dir_neighbor))

                    self._rng.shuffle(candidates)
                    for nx, ny, dir_cell, dir_neighbor in candidates:
                        neighbor: Cell = self.grid[ny][nx]
                        cell.walls[dir_cell] = False
                        neighbor.walls[dir_neighbor] = False

                        if (
                            self._creates_open_area(x, y)
                            or self._creates_open_area(nx, ny)
                        ):
                            cell.walls[dir_cell] = True
                            neighbor.walls[dir_neighbor] = True
                        else:
                            changed = True
                            break
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self._blocked:
                    continue

                cell = self.grid[y][x]
                open_walls = sum(
                    1 for closed in cell.walls.values() if not closed
                )
                if open_walls >= 2:
                    continue

                for dx, dy, dir_cell, dir_neighbor in moves:
                    nx = x + dx
                    ny = y + dy
                    if (
                        0 <= nx < self.width
                        and 0 <= ny < self.height
                        and (nx, ny) not in self._blocked
                        and cell.walls[dir_cell]
                    ):
                        neighbor = self.grid[ny][nx]
                        cell.walls[dir_cell] = False
                        neighbor.walls[dir_neighbor] = False
                        break

    def solve(
        self, entry_x: int, entry_y: int, exit_x: int, exit_y: int
    ) -> str:
        """Find the shortest path from entry to exit using breadth-first search.
        Return a sequence of direction letters ('N', 'E', 'S', 'W').
        Return an empty string if no path exists.
        """
        queue: deque[tuple[int, int, str]] = deque([(entry_x, entry_y, "")])
        visited: set[tuple[int, int]] = {(entry_x, entry_y)}

        moves: list[tuple[Direction, int, int, str]] = [
            (Direction.NORTH, 0, -1, "N"),
            (Direction.EAST, 1, 0, "E"),
            (Direction.SOUTH, 0, 1, "S"),
            (Direction.WEST, -1, 0, "W"),
        ]

        while queue:
            x, y, path = queue.popleft()

            if (x, y) == (exit_x, exit_y):
                return path

            current_cell: Cell = self.grid[y][x]

            for direction, dx, dy, letter in moves:
                if not current_cell.walls[direction]:
                    nx: int = x + dx
                    ny: int = y + dy
                    if (
                        0 <= nx < self.width
                        and 0 <= ny < self.height
                        and (nx, ny) not in visited
                    ):
                        visited.add((nx, ny))
                        queue.append((nx, ny, path + letter))

        return ""

    def export_hex_grid(self) -> list[str]:
        """Serialize each grid row into a string of hexadecimal characters.
        Encode every cell using its to_hex() representation.
        Return the list of formatted row strings.
        """
        hex_rows: list[str] = []
        for row in self.grid:
            row_chars: list[str] = [cell.to_hex() for cell in row]
            hex_rows.append("".join(row_chars))
        return hex_rows
