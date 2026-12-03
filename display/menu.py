from typing import Callable
from display.render import Render, COLOR_THEMES
from mazegen.generator import MazeGenerator
import sys
import shutil
import time


MENU_LINES: int = 8

ANIMATION_SECONDS: float = 1.5

class Menu:
    """Run the interactive menu around a generated maze."""

    def __init__(
        self,
        maze: MazeGenerator,
        regenerate: Callable[[bool], MazeGenerator],
        perfect: bool = True,
    ) -> None:
        self.maze: MazeGenerator = maze
        self.regenerate: Callable[[bool], MazeGenerator] = regenerate
        self.perfect: bool = perfect
        self.show_path: bool = False
        self.theme_idx: int = 0
        self.running: bool = True
        self.path: str = self._solve()

    def _solve(self) -> str:
        """Return the shortest path of the current maze.

        Returns:
            The path as N/E/S/W letters.
        """
        return self.maze.solve(
            entry_x=self.maze.entry[0],
            entry_y=self.maze.entry[1],
            exit_x=self.maze.exit[0],
            exit_y=self.maze.exit[1],
        )

    def _print_menu(self) -> None:
        """Print the menu options."""
        mode = "True" if self.perfect else "False"
        theme_name = COLOR_THEMES[self.theme_idx][0]
        print(
            "=== A-Maze-ing ===\n"
            "1. Re-generate a new maze\n"
            "2. Show / Hide the shortest path\n"
            f"3. Toggle Perfect mode (currently: {mode})\n"
            f"4. Change wall color (currently: {theme_name})\n"
            "5. Quit"
        )

    @staticmethod
    def _clear_screen() -> None:
        """Clear the terminal so the next draw replaces the old one."""
        if sys.stdout.isatty():
            print("\033[2J\033[H", end="", flush=True)

    def _draw(self, path: str | None = None) -> None:
        """Print the current maze, with or without the path.
        
        Args:
            path: the path to draw. None means the current state
                (the full path if shown, nothing otherwise).
        """
        if path is None:
            path = self.path if self.show_path else ""
        _, wall_color, pattern_color = COLOR_THEMES[self.theme_idx]
        renderer = Render(
            self.maze.grid,
            self.maze.entry,
            self.maze.exit,
            wall_color=wall_color,
            pattern_color=pattern_color,
            pattern_42=self.maze.pattern_42,
        )
        print(renderer.render(path))

    def _animate_path(self) -> None:
        """Reveal the shortest path step by step, then redraw the screen.

        Without a terminal, or with an empty path, the screen is simply
        redrawn once.
        """
        if not sys.stdout.isatty() or not self.path:
            self._refresh()
            return
        delay = min(0.05, ANIMATION_SECONDS / len(self.path))
        try:
            for lenght in range(1, len(self.path) + 1):
                print("\033[H", end="")
                self._draw(self.path[:lenght])
                time.sleep(delay)
        except KeyboardInterrupt:
            pass
        self._refresh()

    def _print_size_notice(self) -> None:
        """Warn when the terminal cannot hold the maze and the menu."""
        if not sys.stdout.isatty():
            return
        needed_columns = 4 * self.maze.width + 1
        needed_lines = 2 * self.maze.height + 1 + MENU_LINES
        size = shutil.get_terminal_size()
        if size.columns < needed_columns or size.lines < needed_lines:
            print(
                "Notice: terminal too small "
                f"(need {needed_columns}x{needed_lines}, "
                f"have {size.columns}x{size.lines}). Enlarge it."
            )

    def _print_notice(self) -> None:
        """Print a warning below the menu when the '42' was skipped."""
        if not self.maze.pattern_42:
            print("Error: maze too small to display the '42' pattern.")

    def _refresh(self) -> None:
        """Redraw the maze and menu in place."""
        self._clear_screen()
        self._draw()
        self._print_menu()
        self._print_size_notice()
        self._print_notice()

    def _regenerate_maze(self) -> bool:
        """Replace the maze with a new one, keeping the old on error.

        Returns:
            True if the maze changed and the screen must be redrawn.
        """
        try:
            self.maze = self.regenerate(self.perfect)
            self.path = self._solve()
            return True
        except (OSError, ValueError) as e:
            print(f"Error: {e}")
            return False

    def _handle_choice(self, choice: str) -> bool:
        """Apply one menu choice to the state.

        Args:
            choice: the text typed by the user.

        Returns:
            True if the screen must be redrawn after this choice.
        """
        if choice == "1":
            return self._regenerate_maze()
        elif choice == "2":
            self.show_path = not self.show_path
            if self.show_path:
                self._animate_path()
                return False
            return True
        elif choice == "3":
            self.perfect = not self.perfect
            if not self._regenerate_maze():
                self.perfect = not self.perfect
                return False
            return True
        elif choice == "4":
            self.theme_idx = (self.theme_idx + 1) % len(COLOR_THEMES)
            return True
        elif choice == "5":
            self.running = False
            return False
        else:
            print("Invalid choice, please enter 1, 2, 3, 4 or 5.")
            return False

    def run(self) -> None:
        """Show the maze in an alternative screen and loop until quit."""
        use_alt = sys.stdout.isatty()
        if use_alt:
            print("\033[?1049h", end="", flush=True)
        try:
            self._refresh()
            while self.running:
                try:
                    choice = input("Choice? (1-5): ").strip()
                except EOFError:
                    break
                if self._handle_choice(choice):
                    self._refresh()
        finally:
            if use_alt:
                print("\033[?1049l", end="", flush=True)
