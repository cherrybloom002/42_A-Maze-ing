*This project has been created as part of the 42 curriculum by caguiari and ahodor*

# A-Maze_ing

## Description
**A-Maze-ing** is a configurable maze generator and interactive terminal visualizer written in Python as part of the 42 curriculum. The project reads maze specifications from a configuration file, procedurally generates reproducible mazes (either perfect single-path mazes or imperfect braided mazes with loops and no dead-ends similar to a Pac-Man board), embeds a visible "42" pattern inside the grid when dimensions allow, exports the result in a compact hexadecimal wall-encoding format, and provides an interactive ASCII terminal interface to explore and regenerate mazes.

In addition to the standalone application, the core generation logic is packaged into an independent, reusable Python module (mazegen) ready to be built and installed via pip in future projects.

## Instructions
### Prerequisites
- Python **3.10** or later
- `pip` and `setuptools` (for installing dependencies and building the reusable mazegen package)

### Installation
1. Clone the repository and navigate to the project root:
```bash
git clone <repository-url>
cd <repository-name>
```
2. Install the package in editable mode along with linting and type-checking tools(`flake8`,`mypy`):
```bash
make install
```
### Execution
Run the maze generator using the default `config.txt` file:
```bash
make run
```
Or invoke Python directly with any valid configuration file:
```bash
python3 a-maze-ing.py config.txt
```
### Addictional Makefile Targets
- `make debug`: Launch the program under Python's build-in debugger (`pdb`)
- `make lint`: Run `flake8` and `mypy` static type checks
- `make lint-strict`: Run `flake8` and `mypy --strict`
- `make clean`: Remove `__pychace__`, `.mypy_cache`, `.pytest_cache`, `build`, `dist`, and `*.egg-info` artifacts
### Building the Reusable Package
To build the standalone `mazegen` wheel/source distribution from source inside a virtual enviorment(`venv`):
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install build
python3 -m build
```
This produces the `mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz` distibution archives, which can then be intalled in any project with:
```bash
pip install dist/mazegen-1.0.0-py3-none-any.whl
```
## Configuration File Format
The configuration file is a plain text(.txt) containing one `KEY=VALUE` pair per line. Blank lines and lines starting with # are ignored.

### Mandatory Keys
|Key|Description|Format/Constrains|Example|
|-----|-------------|-------------------|---------|
|`WIDTH`|Number of cells vertically|Positive integer(`> 0`)|`WIDTH=20`|
|`HEIGHT`|Number of cells vertically|Positive integer (`> 0`)| HEIGHT=15 |
|`ENTRY`|Entry cell coordinates|`X, Y` withing grid bounds, not on the `"42"` pattern|ENTRY=19,14|
|`EXIT`|Exit cell coordinates|`X,Y` within grid bounds, distinct from `ENTRY`, not on the `"42"` pattern|`EXIT=19,14`|
|`OUTPUT_FILE`|Destination path for the exported hexadecimal maze file|Non-empty file path string|`OUTPUT_FILE=maze.txt`|
|`PERFECT`|Generation mode flag (`True` = single unique path; `False` = braided loops without dead-ends)|`True` or `False` (case-insensitive)|`PERFECT=True`|
||
### Optional Keys
|Key|Description|Format/Constrains|Example|
|-----|-------------|-------------------|---------|
|`SEED`|Seed for deterministic random generation|Integer, or `None` / empty for non-deterministic generation|`SEED=8`|
||
### Example `config.txt`
```bash
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=8
```
## Output File Format
The generated maze is written to the file specified by `OUTPUT_FILE`:
1. **Grid encoding**: One row per line, where each cell is represented by a single uppercase hexadecimal digit (`0`–`F`) encoding its closed walls as a bitmask:
    * Bit `0` (`1`): North wall
    * Bit `1` (`2`): East wall
    * Bit `2` (`4`): South wall
    * Bit `3` (`8`): West wall
2. **Blank separator line**
3. **Entry coordinates (`X,Y`)**
4. **Exit coordinates (`X,Y`)**
5. **Shortest path** from `ENTRY` to `EXIT` encoded as a sequence of cardinal moves (`N`, `E`, `S`, `W`).
## Maze Generation Algorithm
### Chosen Algorithm
* **Primary Generation (Perfect Maze)**: **Iterative Randomized Depth-First Search (Recursive Backtracker)** implemented with an explicit LIFO stack.
* **Imperfect / Braided Mode (`PERFECT=False`)**: Two-phase post-processing on top of the spanning tree:
    1. Random wall removal (`_make_imperfect`) to introduce multiple independent loops.
    2. Iterative dead-end elimination (`_remove_dead_ends`) that opens walls on cells with fewer than two open passages while guarding against creating 3x3 open areas (`_creates_open_area`).
* **Shortest Path Solver: Breadth-First Search (BFS)** (`MazeGenerator.solve`) over open cardinal passages to guarantee the shortest path in unweighted grids.
#### Why This Algorithm
* **No recursion limit issues**: Using an explicit stack instead of call-stack recursion avoids Python's `RecursionError` on large grids.
* **Guaranteed full connectivity & simplicity**: Carving a spanning tree from the entry cell naturally visits every reachable cell once, ensuring full connectivity and zero loops when `PERFECT=True`, while keeping wall coherence symmetric via `Cell.remove_wall()`.
* **Seamless integration of the "42" pattern**: Pre-marking the centered `7x5` `"42"` cells as visited before carving prevents the generator from breaching them, preserving the intact `"42"` emblem automatically (and emitting a warning if the grid is smaller than `9x7`).
* Playable loop creation & corridor-width control: Extending the spanning tree with controlled wall removals and `3x3` open-area checks produces braided, dead-end-free layouts when `PERFECT=False` without violating maximum corridor width constraints.
### Features & Interactive Display
Running `a_maze_ing.py` launches an alternate-screen ASCII terminal UI (`display.Menu` and `display.Render`) displaying the walls (`+`, `-`, `|`), entry (`S`), exit (`E`), highlighted `"42"` cells, and shortest path (`*`).
Interactive menu options:
1. **Re-generate a new maze**: Generates a new maze using a deterministic PRNG stream seeded from the configuration, updates `OUTPUT_FILE`, and redraws the screen.
2. **Show / Hide the shortest path**: Toggles path visibility, animating the shortest path step-by-step from `S` to `E` when revealed.
3. **Toggle Perfect mode**: Switches between `PERFECT=True` and `PERFECT=False` on the fly, regenerating and saving the updated maze.
4. **Change wall color**: Cycles through four ANSI color themes (`Default`, `Cyan / Yellow`, `Green / Red`, `Magenta / Cyan`) for the walls and the `"42"` pattern.
5. **Quit**: Exits cleanly and restores the original terminal screen buffer.
### Reusable Code (`mazegen`)
The maze generation and solving logic is encapsulated in the standalone `mazegen` package (`mazegen/generator.py` and `mazegen/cell.py`), completely decoupled from configuration parsing and terminal rendering.
#### Package Structure
* `mazegen.MazeGenerator`: Main class handling grid initialization, `"42"` pattern placement, maze generation (`generate`), BFS pathfinding (`solve`), and hexadecimal grid export (`export_hex_grid`).
* `mazegen.Cell` & `mazegen.Direction`: Cell representation with cardinal wall states (`NORTH`, `EAST`, `SOUTH`, `WEST`), symmetric wall removal (`remove_wall`), and hexadecimal conversion (`to_hex`).
#### Usage Example
```python
from mazegen import MazeGenerator

# 1. Instantiate the generator with custom parameters (width, height, entry, exit, seed)
generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    seed=42,
)

# 2. Generate the maze (set perfect=False for a braided maze with loops)
generator.generate(start_x=0, start_y=0, perfect=True)

# 3. Access the generated structure (2D list of Cell objects or hex rows)
grid = generator.grid                  # list[list[Cell]] indexed as grid[y][x]
top_left_cell = grid[0][0]             # inspect top_left_cell.walls[Direction.EAST]
hex_rows = generator.export_hex_grid() # list[str] formatted for output files

# 4. Solve and retrieve the shortest path between any two coordinates
shortest_path = generator.solve(
    entry_x=0,
    entry_y=0,
    exit_x=19,
    exit_y=14,
)
print(f"Shortest path ({len(shortest_path)} steps): {shortest_path}")
```
## Team & Project Management
### Team Roles
* *caguiari*: Core `mazegen` package architecture (`MazeGenerator`, `Cell`, `Direction`), iterative DFS generation, braided/dead-end removal logic, BFS solver, packaging (`pyproject.toml`), configuration parser (parser.py) and hexadecimal file export.
* *ahodor*: CLI entry point (`a_maze_ing.py`), interactive terminal menu (`display/menu.py`), and ANSI ASCII renderer (`display/render.py`).
### Planning & Evolution
1. **Phase 1 — Data Structures & Core Algorithm**: Designed `Cell`, `Direction` bitmasks, and the iterative DFS generator with seed reproducibility and `"42"` pattern masking.
2. **Phase 2 — Config Parser & Output Specification**: Implemented strict validation in `parser.py` and verified hexadecimal wall coherence against `maze_analyzer.py`.
3. **Phase 3 — Imperfect Mode & Dead-End Elimination**: Added loop generation (`_make_imperfect`), `3x3` open-area detection (`_creates_open_area`), and dead-end removal (`_remove_dead_ends`) to support playable braided boards.
4. **Phase 4 — Interactive Terminal Display & Packaging**: Built the ANSI renderer with path animation, multi-theme color cycling, live mode toggling, `Makefile` automation, and standalone `setuptools` wheel packaging.
### Retrospective
* **What worked well**: Separating `mazegen` from `display` and `parser` kept the generator clean, testable, and trivial to package as a reusable `.whl` module. Using explicit stacks and `random.Random` instances ensured both safety on large grids and deterministic reproducibility.
* **What could be improved**: Adding support for additional generation algorithms (such as Prim's or Kruskal's) and an optional graphical frontend alongside the terminal ASCII renderer would further expand customization(example: ` MiniLibX`).
## Tools Used
* **Python 3.10+** (`random`, `collections.deque`, `enum.IntEnum`, `typing`)
* **Build & Packaging**: `setuptools`, `build`, `pip`
* **Quality Assurance & Debugging**: `flake8`, `mypy`, `pdb`, `Makefile`, and the subject's `maze_analyzer.py` validation script
## Resources
* [Maze Generation Algorithms — Jamis Buck (The Buckblog)](https://weblog.jamisbuck.org/2011/2/7/maze-generation-algorithm-recap)
* [Maze Generation Algorithm — Wikipedia](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
* [Breadth-First Search — Wikipedia](https://en.wikipedia.org/wiki/Breadth-first_search)
* [Python typing Module Documentation](https://docs.python.org/3/library/typing.html)
* [Python Packaging User Guide (pyproject.toml)](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
* [ANSI Escape Codes Reference](https://en.wikipedia.org/wiki/ANSI_escape_code)
## AI Usage
AI was used during the research and learning progress of this project.
All code was written and tested manually. Ai assistance was not used to automatically generate complete project solutions.