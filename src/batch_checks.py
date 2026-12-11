"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Detect systematic vertical shift (L-Z) using local ground_z and REF_BASE."""
    evidence, bad_classes = {}, []
    for cls, ref in REF_BASE.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 10:
            continue
        values = [base(b) for b in grp]
        median = round(statistics.median(values), 3)
        bg = [base(b) - g for b in grp if (g := ctx.ground_z(b)) is not None]
        med_bg = round(statistics.median(bg), 3) if len(bg) >= 10 else None
        evidence[f"median_base_{cls.lower()}"] = median
        evidence[f"n_{cls.lower()}"] = len(values)
        if med_bg is not None:
            evidence[f"median_base_minus_ground_{cls.lower()}"] = med_bg
        # Require both deviation from local ground and from REF_BASE to avoid slope/curb false positives.
        ground_bad = med_bg is not None and abs(med_bg) > 0.28
        ref_bad = abs(median - ref) > 0.25
        if ground_bad and ref_bad:
            bad_classes.append(cls)
            evidence[f"ref_{cls.lower()}"] = ref
    flag = ("Car" in bad_classes) or (len(bad_classes) >= 2)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Detect systematic scale error (L-SIZE) against Table 4.3."""
    evidence, flag = {}, False
    for cls, bounds in SIZES.items():
        grp = [b for b in lot if b["label"] == cls]
        if len(grp) < 10:
            continue
        med_l = round(statistics.median(b["l"] for b in grp), 3)
        med_w = round(statistics.median(b["w"] for b in grp), 3)
        med_h = round(statistics.median(b["h"] for b in grp), 3)
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", bounds)) for b in grp)
        rate = round(inside / len(grp), 3)
        out_dims = sum(not (low <= val <= high) for val, (low, high) in zip((med_l, med_w, med_h), bounds))
        evidence[f"median_lwh_{cls.lower()}"] = [med_l, med_w, med_h]
        evidence[f"inside_4_3_{cls.lower()}"] = rate
        evidence[f"n_{cls.lower()}"] = len(grp)
        if rate < 0.25 and out_dims >= 2:
            flag = True
            evidence[f"out_dims_{cls.lower()}"] = out_dims
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy_offset(lot, ctx):
    """Detect whole-lot horizontal offset (L-XY) from points_in centroid and containment gain."""
    samples = []
    in_dx, in_dy = [], []
    for b in lot:
        if b["label"] != "Car" or not (3.0 < math.hypot(b["x"], b["y"]) < 35.0):
            continue
        pts_in = ctx.points_in(b)
        if len(pts_in) >= 15:
            in_dx.append(b["x"] - float(np.mean(pts_in[:, 0])))
            in_dy.append(b["y"] - float(np.mean(pts_in[:, 1])))
        pts = ctx.points(b["frame"])
        gz = ctx.ground_z(b)
        z_min = (gz + 0.20) if gz is not None else (base(b) + 0.20)
        sub = pts[(pts[:, 2] >= z_min) & (pts[:, 2] <= b["z"] + b["h"] / 2 + 0.4)]
        d2 = (sub[:, 0] - b["x"]) ** 2 + (sub[:, 1] - b["y"]) ** 2
        sub = sub[d2 <= (b["l"] / 2 + 2.5) ** 2]
        if len(sub) >= 15:
            samples.append((b, sub))
    if len(samples) < 10:
        return {"flag": False, "type": "L-NONE", "evidence": {}}

    def contained(ox, oy):
        tot = 0
        for b, sub in samples:
            dx = sub[:, 0] - (b["x"] + ox)
            dy = sub[:, 1] - (b["y"] + oy)
            c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
            u = c * dx + s * dy
            v = -s * dx + c * dy
            tot += int(np.count_nonzero((np.abs(u) <= b["l"] / 2) & (np.abs(v) <= b["w"] / 2)))
        return tot

    pts_0 = contained(0.0, 0.0)
    best_pts, best_dx, best_dy = pts_0, 0.0, 0.0
    for ox in np.linspace(-0.8, 0.8, 9):
        for oy in np.linspace(-0.8, 0.8, 9):
            cnt = contained(float(ox), float(oy))
            if cnt > best_pts:
                best_pts, best_dx, best_dy = cnt, round(float(ox), 2), round(float(oy), 2)
    gain = round((best_pts - pts_0) / max(1, pts_0), 3)
    evidence = {
        "n_car_samples": len(samples),
        "pts_in_0": pts_0,
        "pts_in_best": best_pts,
        "gain_ratio": gain,
        "suggested_dx": best_dx,
        "suggested_dy": best_dy,
    }
    if in_dx:
        evidence["median_in_offset_xy"] = [round(statistics.median(in_dx), 3), round(statistics.median(in_dy), 3)]
    flag = gain > 0.25 and math.hypot(best_dx, best_dy) >= 0.25
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_cyclist_yaw(lot, ctx):
    """Detect flipped Cyclist headings (L-YAW) relative to nearest Car within 8 m."""
    pairs, opp = 0, 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        dyaw = abs(b["yaw"] - nearest["yaw"]) % math.tau
        dyaw = min(dyaw, math.tau - dyaw)
        pairs += 1
        if dyaw > math.radians(135):
            opp += 1
    if pairs < 10:
        return {"flag": False, "type": "L-NONE", "evidence": {}}
    rate = round(opp / pairs, 3)
    flag = rate > 0.38
    return {
        "flag": flag,
        "type": "L-YAW" if flag else "L-NONE",
        "evidence": {"n_pairs": pairs, "n_opposite_135": opp, "opposite_rate": rate},
    }


def batch_rule_error_rates(lot, ctx):
    """Summarize E2/E3/E6 box-rule flag rates per lot (informational; never flags L-OTHER)."""
    n = len(lot)
    if not n:
        return {"flag": False, "type": "L-NONE", "evidence": {}}
    e2 = sum(bool(rule_base(b, ctx)) for b in lot)
    e3 = sum(bool(rule_size(b, ctx)) for b in lot)
    e6 = sum(bool(rule_points(b, ctx)) for b in lot)
    return {
        "flag": False,
        "type": "L-NONE",
        "evidence": {"n": n, "e2_rate": round(e2 / n, 3), "e3_rate": round(e3 / n, 3), "e6_rate": round(e6 / n, 3)},
    }


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
