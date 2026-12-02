from mazegen.cell import Cell, Direction


PATH_STEPS: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}


WALL_COLORS: tuple[tuple[str, str], ...] = (
    ("Default", ""),
    ("Cyan", "\033[36m"),
    ("Yellow", "\033[33m"),
    ("Green", "\033[32m"),
    ("Magenta", "\033[35m"),
)
RESET_COLOR: str = "\033[0m"


class Render:
    """Render a maze grid as an ASCII picture.

    Attributes:
        grid: the maze grid, indexed grid[y][x].
        entry: entry coordinates (x, y).
        exit_point: exit coordinates (x, y).
        width: number of cells per row.
        height: number of rows of cells.
    """
    def __init__(
        self,
        grid: list[list[Cell]],
        entry: tuple[int, int],
        exit_point: tuple[int, int],
        wall_color: str = "",
    ) -> None:
        self.grid: list[list[Cell]] = grid
        self.entry: tuple[int, int] = entry
        self.exit_point: tuple[int, int] = exit_point
        self.height: int = len(grid)
        self.width: int = len(grid[0])
        self.wall_color: str = wall_color

    def _make_canvas(self) -> list[list[str]]:
        """Create an empty canvas with the cell corners placed.

        Returns:
            (2 * height + 1) lines by (4 * width + 1) columns, filled
            with spaces except for a "+" at every corner.
        """
        lines = 2 * self.height + 1
        columns = 4 * self.width + 1
        canvas: list[list[str]] = [[" "] * columns for _ in range(lines)]
        for line in range(0, lines, 2):
            for column in range(0, columns, 4):
                canvas[line][column] = "+"
        return canvas

    def _draw_walls(self, canvas: list[list[str]]) -> None:
        """Draw the closed walls of the grid onto the canvas, in place.

        Args:
            canvas: the character canvas made by _make_canvas.
        """
        last_y = self.height - 1
        last_x = self.width - 1
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                if cell.walls[Direction.NORTH]:
                    for i in range(1, 4):
                        canvas[2 * y][4 * x + i] = "-"
                if cell.walls[Direction.WEST]:
                    canvas[2 * y + 1][4 * x] = "|"
                if x == last_x and cell.walls[Direction.EAST]:
                    canvas[2 * y + 1][4 * x + 4] = "|"
                if y == last_y and cell.walls[Direction.SOUTH]:
                    for i in range(1, 4):
                        canvas[2 * y + 2][4 * x + i] = "-"

    @staticmethod
    def _mark_cell(
        canvas: list[list[str]],
        point: tuple[int, int],
        symbol: str
    ) -> None:
        """Put a symbol in the centre of a cell, in place.

        Args:
            canvas: the character canvas made by _make_canvas.
            point: the cell coordinates (x, y).
            symbol: the single character to draw.
        """
        x, y = point
        canvas[2 * y + 1][4 * x + 2] = symbol

    def _path_cells(
        self,
        path: str
    ) -> list[tuple[int, int]]:
        """Return every cell visited by a path, start included.

        Args:
            entry: the starting cell coordinates (x, y).
            path: moves as N/E/S/W letters, as returned by solve().

        Returns:
            The cells from the entry to the end of the path, in order.
            An empty path gives only the entry.

        Raises:
            ValueError: if the path contains a letter other than N/E/S/W.
        """
        x, y = self.entry
        trail: list[tuple[int, int]] = [(x, y)]
        for letter in path:
            if letter not in PATH_STEPS:
                raise ValueError(f"Invalid move in path: {letter!r}")
            dx, dy = PATH_STEPS[letter]
            x += dx
            y += dy
            trail.append((x, y))
        return trail

    @staticmethod
    def _colorize_line(row: list[str], color: str) -> str:
        """Apply an ANSI color code to wall characters in a single row."""
        if not color:
            return "".join(row)
        out: list[str] = []
        for ch in row:
            if ch in ("+", "-", "|"):
                out.append(f"{color}{ch}{RESET_COLOR}")
            else:
                out.append(ch)
        return "".join(out)

    def render(self, path: str = "", wall_color: str | None = None) -> str:
        """Render the maze as an ASCII picture.

        Args:
            path: shortest path as N/E/S/W letters. An empty string
                means the path is not drawn.

        Returns:
            The whole picture as one string, lines separated by "\\n".

        Raises:
            ValueError: if the path contains an invalid move.
        """
        canvas = self._make_canvas()
        self._draw_walls(canvas)
        if path:
            for cell in self._path_cells(path):
                self._mark_cell(canvas, cell, "*")
        self._mark_cell(canvas, self.entry, "S")
        self._mark_cell(canvas, self.exit_point, "E")
        active_color = self.wall_color if wall_color is None else wall_color
        return "\n".join(
            self._colorize_line(row, active_color) for row in canvas
        )
