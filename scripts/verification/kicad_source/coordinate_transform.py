"""Sheet coordinates are integers in KiCad schematic internal units (10 nm)."""
from decimal import Decimal


def point(at):
    values = [Decimal(v)*100000 for v in at[1:3]]
    if len(values) != 2 or any(not v.is_finite() or v != int(v) for v in values):
        raise ValueError("Coordinate cannot be represented exactly")
    return tuple(map(int, values))


def endpoint(origin, local, rotation, mirror):
    # Library y points up. Rotate CCW on a sheet whose y points down.
    x, y = local[0], -local[1]
    if rotation not in (0, 90, 180, 270) or mirror not in ("", "x", "y"):
        raise ValueError("Unsupported orientation")
    for _ in range(rotation//90):
        x, y = y, -x
    if mirror == "x":
        y = -y
    if mirror == "y":
        x = -x
    return origin[0]+x, origin[1]+y
