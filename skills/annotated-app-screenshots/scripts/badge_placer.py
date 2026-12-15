#!/usr/bin/env python3
"""Pick numbered-badge positions that do not cover text, and emit an SVG overlay.
Standard library only.

Usage:
  python3 badge_placer.py layout.json [--svg overlay.svg]
  python3 badge_placer.py --self-test

layout.json: {"viewport": [w, h], "safe_top": 63, "safe_bottom": 80, "badge": 28,
              "targets": [{"n": 1, "box": [x, y, w, h]}, ...],
              "text": [[x, y, w, h], ...],
              optional per target "pos": [x, y] for a manual badge position}
"""
import json
import sys

GAP = 6


def overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    w = min(ax + aw, bx + bw) - max(ax, bx)
    h = min(ay + ah, by + bh) - max(ay, by)
    return max(0, w) * max(0, h)


def seg_hits_rect(p, q, r, steps=40):
    x, y, w, h = r
    for i in range(steps + 1):
        t = i / steps
        px, py = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if x <= px <= x + w and y <= py <= y + h:
            return True
    return False


def candidates(box, s):
    x, y, w, h = box
    cy, cx = y + (h - s) / 2, x + (w - s) / 2
    return [("right", x + w + GAP, cy), ("left", x - s - GAP, cy),
            ("above", x, y - s - GAP), ("below", x, y + h + GAP),
            ("above-right", x + w - s, y - s - GAP), ("below-right", x + w - s, y + h + GAP),
            ("above-center", cx, y - s - GAP), ("below-center", cx, y + h + GAP)]


def place(layout):
    vw, vh = layout["viewport"]
    top, bottom, s = layout.get("safe_top", 0), layout.get("safe_bottom", 0), layout.get("badge", 28)
    texts = [tuple(t) for t in layout.get("text", [])]
    placed, result = [], []
    for t in layout["targets"]:
        box = tuple(t["box"])
        if "pos" in t:
            bx, by = t["pos"]
            result.append((t["n"], "manual", bx, by, sum(overlap((bx, by, s, s), r) for r in texts), False, box))
            placed.append((bx, by, s, s))
            continue
        best = None
        for order, (name, bx, by) in enumerate(candidates(box, s)):
            rect = (bx, by, s, s)
            inside = 0 <= bx and bx + s <= vw and top <= by and by + s <= vh - bottom
            if not inside:
                continue
            ov = sum(overlap(rect, r) for r in texts) + sum(overlap(rect, p) * 10 for p in placed)
            ov += overlap(rect, box) * 10
            centre = (bx + s / 2, by + s / 2)
            anchor = (min(max(centre[0], box[0]), box[0] + box[2]), min(max(centre[1], box[1]), box[1] + box[3]))
            cross = any(seg_hits_rect(centre, anchor, r) for r in texts)
            key = (ov, cross, order)
            if best is None or key < best[0]:
                best = (key, name, bx, by, ov, cross)
        if best is None:
            raise ValueError(f"target {t['n']}: no candidate fits the safe area; give 'pos' or split the shot")
        _, name, bx, by, ov, cross = best
        placed.append((bx, by, s, s))
        result.append((t["n"], name, bx, by, ov, cross, box))
    return result


def svg(layout, res):
    vw, vh = layout["viewport"]
    s = layout.get("badge", 28)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw}" height="{vh}" viewBox="0 0 {vw} {vh}">']
    for n, _, bx, by, _, _, (x, y, w, h) in res:
        cx, cy = bx + s / 2, by + s / 2
        ax, ay = min(max(cx, x), x + w), min(max(cy, y), y + h)
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#e11d48" stroke-width="3" rx="6"/>')
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{ax}" y2="{ay}" stroke="#e11d48" stroke-width="2"/>')
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="{s / 2}" fill="#e11d48"/>')
        parts.append(f'<text x="{cx}" y="{cy + 5}" font-family="Arial" font-size="15" font-weight="700" '
                     f'fill="#fff" text-anchor="middle">{n}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


EXAMPLE = {"viewport": [390, 844], "safe_top": 63, "safe_bottom": 80, "badge": 28,
           "targets": [{"n": 1, "box": [16, 120, 160, 44]}, {"n": 2, "box": [300, 700, 74, 40]}],
           "text": [[16, 172, 358, 20], [190, 128, 180, 24], [16, 650, 260, 18]]}


def self_test():
    res = {r[0]: r for r in place(EXAMPLE)}
    assert res[1][1] != "right", "label to the right must push badge 1 elsewhere"
    assert all(r[4] == 0 and not r[5] for r in res.values()), res
    for _, _, bx, by, *_ in res.values():
        assert by >= 63 and by + 28 <= 844 - 80
    try:
        place({"viewport": [100, 100], "safe_top": 40, "safe_bottom": 40, "badge": 28,
               "targets": [{"n": 1, "box": [0, 0, 100, 100]}], "text": []})
        raise AssertionError("must refuse when nothing fits")
    except ValueError:
        pass
    assert svg(EXAMPLE, place(EXAMPLE)).count("<circle") == 2
    print("SELF-TEST PASS")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a:
        layout = json.load(open(a[0], encoding="utf-8"))
        res = place(layout)
        for n, name, bx, by, ov, cross, _ in res:
            print(f"badge {n} -> ({bx:g}, {by:g}) {name}, text overlap {ov:g} px2, "
                  f"arrow crosses text: {'yes' if cross else 'no'}")
        if "--svg" in a:
            path = a[a.index("--svg") + 1]
            open(path, "w", encoding="utf-8").write(svg(layout, res))
            print(f"SVG overlay written: {path} ({len(res)} boxes, {len(res)} badges, {len(res)} arrows)")
    else:
        print(__doc__)
        sys.exit(2)
