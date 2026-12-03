from mazegen.cell import Cell, Direction


PATH_STEPS: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}

COLOR_THEMES: tuple[tuple[str, str, str], ...] = (
    ("Default", "", "\033[97m"),
    ("Cyan / Yellow", "\033[36m", "\033[33m"),
    ("Green / Red", "\033[32m", "\033[31m"),
    ("Magenta / Cyan", "\033[35m", "\033[36m"),
)

RESET_COLOR: str = "\033[0m"


class Render:
    """Render a maze grid as an ASCII picture."""

    def __init__(
        self,
        grid: list[list[Cell]],
        entry: tuple[int, int],
        exit_point: tuple[int, int],
        wall_color: str = "",
        pattern_42: set[tuple[int, int]] | None = None,
        pattern_color: str = "",
    ) -> None:
        self.grid: list[list[Cell]] = grid
        self.entry: tuple[int, int] = entry
        self.exit_point: tuple[int, int] = exit_point
        self.height: int = len(grid)
        self.width: int = len(grid[0])
        self.wall_color: str = wall_color
        self.pattern_color: str = pattern_color
        self.pattern_42: set[tuple[int, int]] = (
            set(pattern_42) if pattern_42 is not None else set()
        )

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

    def _color_42_pattern(
        self,
        canvas: list[list[str]],
        color_grid: list[list[str]],
        color: str,
    ) -> None:
        """Color '42' pattern walls with their own ANSI color.
            
        Args:
            canvas: the character canvas with the walls already drawn.
            color_grid: per-character color codes, edited in place.
            color: the ANSI escape code used for the pattern walls.
        """
        if not color or not self.pattern_42:
            return
        max_r = len(canvas) - 1
        max_c = len(canvas[0]) - 1
        for x, y in self.pattern_42:
            if 0 <= x < self.width and 0 <= y < self.height:
                r0, r1 = 2 * y, 2 * y + 2
                c0, c1 = 4 * x, 4 * x + 4
                for r in range(r0, min(r1 + 1, len(canvas))):
                    for c in range(c0, min(c1 + 1, len(canvas[0]))):
                        is_border = r in (r0, r1) or c in (c0, c1)
                        if is_border and canvas[r][c] in ("+", "-", "|"):
                            if not (r == 0 and r0 == 0 and c == max_c):
                                color_grid[r][c] = color
                if r1 <= max_r and c1 <= max_c and canvas[r1][c1] == "+":
                    color_grid[r1][c1] = color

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
    def _colorize_line(
        row: list[str],
        row_color: list[str],
        default_wall_color: str,
    ) -> str:
        """Apply a default ANSI wall color to one row."""
        out: list[str] = []
        for ch, cell_color in zip(row, row_color):
            if ch in ("+", "-", "|"):
                color = cell_color if cell_color else default_wall_color
                if color:
                    out.append(f"{color}{ch}{RESET_COLOR}")
                else:
                    out.append(ch)
            else:
                out.append(ch)
        return "".join(out)

    def render(self, path: str = "", wall_color: str | None = None) -> str:
        """Render the maze as an ASCII picture.

        Args:
            path: shortest path as N/E/S/W letters. An empty string
                means the path is not drawn.
            wall_color: optional ANSI escape code override for walls.

        Returns:
            The whole picture as one string, lines separated by "\\n".

        Raises:
            ValueError: if the path contains an invalid move.
        """
        canvas = self._make_canvas()
        color_grid: list[list[str]] = [
            [""] * len(canvas[0]) for _ in range(len(canvas))
        ]
        self._draw_walls(canvas)
        self._color_42_pattern(canvas, color_grid, self.pattern_color)
        if path:
            for cell in self._path_cells(path):
                self._mark_cell(canvas, cell, "*")
        self._mark_cell(canvas, self.entry, "S")
        self._mark_cell(canvas, self.exit_point, "E")
        active_color = self.wall_color if wall_color is None else wall_color
        return "\n".join(
            self._colorize_line(row, row_colors, active_color)
            for row, row_colors in zip(canvas, color_grid)
        )
