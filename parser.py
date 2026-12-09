from typing import Any


def parse_config(filepath: str) -> dict[str, Any]:
    """Read and validate key-value maze settings from a confcliguration file.
    Check required keys, positive dimensions, boolean flags,
    and coordinate bounds.
    Parse an optional integer seed and return a typed configuration dictionary.
    """
    couples: dict[str, str] = {}

    with open(filepath, "r", encoding="utf-8") as c:
        for line in c:
            clean_line: str = line.strip()
            if not clean_line:
                continue
            if clean_line.startswith('#'):
                continue
            if '=' not in clean_line:
                raise ValueError(f"Invalid line format: {clean_line}")
            key, value = clean_line.split('=', 1)
            couples[key.strip()] = value.strip()

    mandatory_keys: list[str] = [
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "PERFECT",
        "OUTPUT_FILE",
    ]
    for k in mandatory_keys:
        if k not in couples:
            raise ValueError(f"Missing mandatory parameter: {k}")

    width: int = int(couples["WIDTH"])
    height: int = int(couples["HEIGHT"])
    if width <= 0 or height <= 0:
        raise ValueError("WIDTH and HEIGHT must be greater than 0")

    perfect_str: str = couples["PERFECT"].strip().lower()
    if perfect_str not in ("true", "false"):
        raise ValueError("PERFECT must be True or False")
    perfect: bool = (perfect_str == "true")

    output_file: str = couples["OUTPUT_FILE"].strip()
    if not output_file:
        raise ValueError("OUTPUT_FILE cannot be empty")

    parts_1: list[str] = couples["ENTRY"].strip().split(",")
    if len(parts_1) != 2:
        raise ValueError("ENTRY must be in format X,Y")
    entry_coord: tuple[int, int] = (
        int(parts_1[0].strip()),
        int(parts_1[1].strip()),
    )

    parts_2: list[str] = couples["EXIT"].strip().split(',')
    if len(parts_2) != 2:
        raise ValueError("EXIT must be in format X,Y")
    exit_coord: tuple[int, int] = (
        int(parts_2[0].strip()),
        int(parts_2[1].strip()),
    )

    if not (0 <= entry_coord[0] < width and 0 <= entry_coord[1] < height):
        raise ValueError("ENTRY coordinates are out of grid bounds")
    if not (0 <= exit_coord[0] < width and 0 <= exit_coord[1] < height):
        raise ValueError("EXIT coordinates are out of grid bounds")
    if entry_coord == exit_coord:
        raise ValueError("ENTRY and EXIT cannot be the same cell")

    raw_seed: str = couples.get("SEED", "").strip()
    seed: int | None = None
    if raw_seed and raw_seed.lower() not in ("none", "to_add"):
        seed = int(raw_seed)

    return {
        "width": width,
        "height": height,
        "entry": entry_coord,
        "exit": exit_coord,
        "perfect": perfect,
        "output_file": output_file,
        "seed": seed,
    }
