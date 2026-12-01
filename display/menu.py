from typing import Any, Callable
from display import Render
from mazegen.generator import MazeGenerator
import shutil
import sys


class Menu:
    """Run the interactive menu around a generated maze.

    Attributes:
        maze: the maze currently displayed.
        regenerate: function returning a brand new generated maze.
        path: shortest path of the current maze, as N/E/S/W letters.
        show_path: True when the path must be drawn.
        running: False once the user chose to quit.
    """

    def __init__(
        self,
        maze: MazeGenerator,
        regenerate: Callable[[], MazeGenerator],
    ) -> None:
        self.maze: MazeGenerator = maze
        self.regenerate: Callable[[], MazeGenerator] = regenerate
        self.show_path: bool = False
        self.running: bool = True
        self.path: str = self._solve()

    def _solve(self):
        """Return the shortest path of the current maze.

        Returns:
            The path as N/E/S/W letters.
        """
        return self.maze.solve(
            entry_x=self.maze.entry[0],
            entry_y=self.maze.entry[1],
            exit_x=self.maze.exit[0],
            exit_y=self.maze.exit[1]
        )

    @staticmethod
    def _print_menu() -> None:
        """Print the menu options."""
        print(
            "=== A-Maze-ing ===\n"
            "1. Re-generate a new maze\n"
            "2. Show / Hide the shortest path\n"
            "3. Quit"
        )

    @staticmethod
    def _clear_screen() -> None:
        """Clear the terminal so the next draw replaces the old one."""
        if sys.stdout.isatty():
            print("\033[2J\033[H", end="", flush=True)

    def _draw(self) -> None:
        """Print the current maze, with or without the path."""
        renderer = Render(
            self.maze.grid, self.maze.entry, self.maze.exit
        )
        print(renderer.render(self.path if self.show_path else ""))

    def _refresh(self) -> None:
        """Redraw the maze and menu in place."""
        self._clear_screen()
        self._draw()
        self._print_menu()

    def _regenerate_maze(self) -> bool:
        """Replace the maze with a new one, keeping the old on error.

        Returns:
            True if the maze changed and the screen must be redrawn.
        """
        try:
            self.maze = self.regenerate()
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
            return True
        elif choice == "3":
            self.running = False
            return False
        else:
            print("Invalid choice, please enter 1, 2 or 3.")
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
                    choice = input("Choice? (1-3): ").strip()
                except EOFError:
                    break
                if self._handle_choice(choice):
                    self._refresh()
        finally:
            if use_alt:
                print("\033[?1049h", end="", flush=True)
