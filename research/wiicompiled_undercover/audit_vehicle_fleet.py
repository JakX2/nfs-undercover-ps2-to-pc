#!/usr/bin/env python3
"""Join private RX9E69 type/geometry inventories. Asset evidence only, not runtime eligibility."""
import argparse
import json
from pathlib import Path
import re

from audit_vehicle_geometry import name_hash

STEMS = ("BASE", "KIT00_BODY", "KIT00_DAMAGE0_BODY", "KIT00_DAMAGE1_BODY", "KIT00_FRONT_TIRE")
TIERS = "ABCDE"
LIMIT = 64 * 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def family_for(entry):
    # Allow extracted directory/ZIP prefixes; match only the final family/path.
    fields = entry.replace("\\", "/").split("/")
    require(len(fields) >= 2 and fields[-1].upper() == "GEOMETRY.BIN" and
            re.fullmatch(r"[A-Z0-9_]+", fields[-2].upper()), "invalid geometry path")
    return fields[-2].upper()


def join(types, inventory):
    require(isinstance(types, list) and 1 <= len(types) <= 256, "invalid type list")
    require(inventory["errors"] == [], "incomplete geometry inventory")
    containers = {}
    for container in inventory["containers"]:
        family = family_for(container["entry"])
        require(family not in containers, f"ambiguous geometry family: {family}")
        models = {}
        for model in container["models"]:
            h = model["hash"]
            require(re.fullmatch(r"[0-9A-F]{8}", h) is not None, "invalid model hash")
            require(h not in models, f"duplicate model hash in {family}")
            require(type(model["decoded_bytes"]) is int and 8 <= model["decoded_bytes"] <= LIMIT,
                    "invalid decoded size")
            name = model["name"]
            require((name is None and model["name_provenance"] == "unresolved" and model["storage"] == "wrapped") or
                    (isinstance(name, str) and model["name_provenance"] == "raw_verified" and model["storage"] == "raw"
                     and f"{name_hash(name):08X}" == h), "inconsistent model provenance")
            models[h] = model
        containers[family] = (container["entry"], models)
    rows, seen = [], set()
    for i, t in enumerate(types):
        name, category = t["name"], t["category"]
        require(type(t["id"]) is int and t["id"] == i and type(category) is int and category in (0, 1, 2),
                "invalid type ID or category")
        require(re.fullmatch(r"[A-Z0-9_]+", name) is not None and name not in seen and
                t["geometry"] == "CARS\\" + name + "\\GEOMETRY.BIN", "invalid type name/path")
        seen.add(name)
        entry, models = containers.get(name, (None, {}))
        families = {}
        for stem in STEMS:
            tiers = {}
            for tier in TIERS:
                expected = f"{name}_{stem}_{tier}"
                h = f"{name_hash(expected):08X}"
                m = models.get(h)
                if m is None:
                    tiers[tier] = None
                    continue
                if m["name"] is not None and m["name"].upper() != expected:
                    evidence = "raw_name_conflict"
                else:
                    evidence = "raw_verified" if m["name"] is not None else "hash_only"
                tiers[tier] = dict(expected_name=expected, hash=h, decoded_bytes=m["decoded_bytes"],
                                   evidence=evidence, actual_name=m["name"])
            families[stem] = tiers
        rows.append(dict(id=i, name=name, category=category, entry=entry, model_count=len(models),
                         families=families))
    return dict(vehicles=rows, unmatched_types=[r["id"] for r in rows if r["entry"] is None],
                extra_families=sorted(set(containers)-seen),
                matched_records=sum(r["model_count"] for r in rows),
                total_records=sum(len(m) for _, m in containers.values()))


def available(row, stem, tier):
    m = row["families"][stem][tier]
    return m is not None and m["evidence"] != "raw_name_conflict"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("types", type=Path)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        for p in (args.types, args.inventory):
            require(p.stat().st_size <= LIMIT, "input JSON too large")
        report = join(json.loads(args.types.read_text(encoding="utf-8")),
                      json.loads(args.inventory.read_text(encoding="utf-8")))
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2)
        print(f'vehicles={len(report["vehicles"])} unmatched={len(report["unmatched_types"])} '
              f'extra_families={len(report["extra_families"])} matched_records={report["matched_records"]} '
              f'total_records={report["total_records"]}')
        return int(bool(report["unmatched_types"]))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
