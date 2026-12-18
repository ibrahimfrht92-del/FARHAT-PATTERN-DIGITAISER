"""Validate optional native construction entities independently of the cutting path."""
import math
import re

from curves import flatten
from geometry import polygon

ID = re.compile(r"[a-f0-9]{32}")
KINDS = {"L": (), "A": ("b",), "C": ("c", "d"), "B": ("c", "d", "e")}
LIMIT = 5000
ERROR = "Invalid construction geometry / هندسة إنشائية غير صالحة"


def validate_path(nodes, closed):
    if not isinstance(nodes, list) or not 2 <= len(nodes) <= LIMIT:
        raise ValueError(ERROR)
    for node in nodes:
        if not isinstance(node, dict) or node.get("k") not in KINDS:
            raise ValueError(ERROR)
        kind = node["k"]
        fields = KINDS[kind]
        if node.keys() != {"p", "k", *fields}:
            raise ValueError(ERROR)
        for field in ("p", *(key for key in fields if key != "b")):
            point = node[field]
            if not isinstance(point, list) or len(point) != 2 or not all(
                type(value) in (int, float) and math.isfinite(value) and abs(value) < 10000
                for value in point
            ):
                raise ValueError(ERROR)
        if kind == "A" and (type(node["b"]) not in (int, float) or not 1e-8 <= abs(node["b"]) <= 1):
            raise ValueError(ERROR)
    if not closed and nodes[-1]["k"] != "L":
        raise ValueError(ERROR)
    # The last open node owns no segment. Its line back to the first point
    # adds its coordinate only, so there is no fabricated closing segment.
    if not closed and nodes[0]["p"] == nodes[-1]["p"]:
        raise ValueError("Close the path explicitly / أغلق المسار صراحةً")
    ring = flatten(nodes)
    if closed:
        polygon([ring])
    return ring


def validate_entities(entities):
    if not isinstance(entities, list) or len(entities) > LIMIT:
        raise ValueError(ERROR)
    seen = set()
    vertices = 0
    for entity in entities:
        if (not isinstance(entity, dict) or entity.keys() != {"id", "layer", "closed", "nodes"}
                or not isinstance(entity["id"], str) or not ID.fullmatch(entity["id"])
                or entity["id"] in seen or entity["layer"] != "CONSTRUCTION"
                or type(entity["closed"]) is not bool):
            raise ValueError(ERROR)
        seen.add(entity["id"])
        vertices += len(validate_path(entity["nodes"], entity["closed"]))
        if vertices > 100000:
            raise ValueError("Construction display limit exceeded / تجاوز الحد الأقصى للعرض")


def image_assets(original):
    """New manual records have explicit provenance and no image assets."""
    if original.get("origin") == "manual":
        if any(original.get(key) is not None for key in ("source", "job", "calibration", "raw")):
            raise ValueError("Unexpected source data on manual pattern")
        return ()
    source, job = original["source"], original["job"]
    if not re.fullmatch(r"[a-f0-9]{64}\.photo", source) or not ID.fullmatch(job):
        raise ValueError("Invalid pattern image reference")
    return source, job + ".png"
