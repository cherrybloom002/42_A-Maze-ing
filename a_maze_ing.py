from mazegen import MazeGenerator
from display import Menu
from parser import parse_config
import random
import sys
from typing import Any


def write_output(cfg: dict[str, Any], maze: MazeGenerator) -> None:
    """Write the generated maze grid, entry, exit, and solution path to disk.
    Compute the shortest path from entry to exit using maze.solve().
    Format the output file using the configured output_file path.
    """
    path: str = maze.solve(
        entry_x=cfg["entry"][0],
        entry_y=cfg["entry"][1],
        exit_x=cfg["exit"][0],
        exit_y=cfg["exit"][1],
    )

    with open(cfg["output_file"], "w", encoding="utf-8") as out:
        for row in maze.export_hex_grid():
            out.write(row + "\n")
        out.write("\n")
        out.write(f"{cfg['entry'][0]},{cfg['entry'][1]}\n")
        out.write(f"{cfg['exit'][0]},{cfg['exit'][1]}\n")
        out.write(f"{path}\n")


def main() -> None:
    """Parse CLI arguments and run the maze generation and menu loop.
    Build the initial maze, save its output file, and start the UI menu.
    Handle configuration, file, and value errors cleanly on exit.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        sys.exit(1)

    try:
        cfg = parse_config(sys.argv[1])

        maze: MazeGenerator = MazeGenerator(
            width=cfg["width"],
            height=cfg["height"],
            entry=cfg["entry"],
            exit=cfg["exit"],
            seed=cfg["seed"],
        )

        maze.generate(
            start_x=cfg["entry"][0],
            start_y=cfg["entry"][1],
            perfect=cfg["perfect"],
        )

        write_output(cfg, maze)

        regen_rng = random.Random(cfg["seed"])

        def regenerate(perfect: bool) -> MazeGenerator:
            """Create, generate, and write a new maze using the next seed.
            Preserve grid dimensions, entry, exit,
            and the requested perfect mode.
            Return the newly generated MazeGenerator instance.
            """
            new_maze = MazeGenerator(
                width=cfg["width"],
                height=cfg["height"],
                entry=cfg["entry"],
                exit=cfg["exit"],
                seed=regen_rng.getrandbits(64),
            )
            new_maze.generate(
                start_x=cfg["entry"][0],
                start_y=cfg["entry"][1],
                perfect=perfect,
            )
            write_output(cfg, new_maze)
            return new_maze

        Menu(maze, regenerate, perfect=cfg["perfect"]).run()

    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
