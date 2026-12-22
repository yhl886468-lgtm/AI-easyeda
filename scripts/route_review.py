"""Review native mil Line objects. Candidates only, never edit."""
import json
import math
from pathlib import Path
from collections import defaultdict
from itertools import combinations


# Screening tolerance in degrees, independent of track length and CAD clearance.
RIGHT_COS = math.sin(math.radians(0.5))


def inspect(lines):
    joints = defaultdict(list)
    result = []
    for line in lines:
        if line.get("layer") not in (1, 2, *range(15, 47)) or not line.get("net"):
            continue
        a, b = [(round(line[k+"X"], 3), round(line[k+"Y"], 3)) for k in ("start", "end")]
        name = line["primitiveId"]
        dx, dy = (abs(x-y) for x, y in zip(a, b))
        if max(dx, dy) < .001:
            result.append(["zero", name])
            continue
        if min(dx, dy, abs(dx-dy)) > .01:
            result.append(["oblique", name, a, b])
        for p, q in ((a, b), (b, a)):
            joints[(line["layer"], line["net"], p)].append((name, q))
    for key, arms in joints.items():
        if len(arms) != 2:
            continue
        p = key[-1]
        u, v = [(q[0]-p[0], q[1]-p[1]) for _, q in arms]
        if abs(u[0]*v[0]+u[1]*v[1]) <= RIGHT_COS*math.hypot(*u)*math.hypot(*v):
            result.append(["right-angle", key, [i for i, _ in arms]])
    return result


def path_review(data):
    """Trace endpoint chains on each layer. Never infer connectivity through a via."""
    groups = defaultdict(lambda: defaultdict(list))
    contacts = defaultdict(list)
    for kind in ("Pad", "Via"):
        for item in data.get(kind, []):
            contacts[item["net"]].append((kind, item))

    # Component pads are separate from independent PCB pads in bridge snapshots.
    for pins in data.get("pads", {}).values():
        for pin in pins:
            contacts[pin["net"]].append(("Pad", pin))

    def contact(layer, net, p):
        for kind, item in contacts[net]:
            x, y = p[0]-item["x"], p[1]-item["y"]
            if kind == "Via":
                if math.hypot(x, y) <= item["diameter"]/2 + .001:
                    return "via"
                continue
            if item["layer"] not in (layer, 12):
                continue
            shape, w, h = item["pad"][:3]
            if shape not in ("RECT", "OVAL", "ELLIPSE"):
                continue
            if shape == "ELLIPSE":
                if math.hypot(x, y) <= h/2:
                    return "pad"
                continue
            angle = math.radians(item.get("rotation", 0))
            c, s = math.cos(angle), math.sin(angle)
            if abs(x*c+y*s) <= w/2+.001 and abs(y*c-x*s) <= h/2+.001:
                return "pad"
        return None

    flags = []
    for line in data["Line"]:
        layer, net = line.get("layer"), line.get("net")
        if not net or layer not in (1, 2, *range(15, 47)):
            continue
        a, b = [(round(line[k+"X"], 3), round(line[k+"Y"], 3)) for k in ("start", "end")]
        if a == b:
            continue
        graph = groups[layer, net]
        graph[a].append((b, line))
        graph[b].append((a, line))

    for (layer, net), graph in groups.items():
        nodes = {p: contact(layer, net, p) for p in graph}
        stops = {p for p in graph if len(graph[p]) != 2 or nodes[p]}
        visited = set()
        for p, arms in graph.items():
            if len(arms) > 2:
                for (a, first), (b, second) in combinations(arms, 2):
                    if "via" not in (nodes[a], nodes[b]):
                        continue
                    dot = sum((i-k)*(j-k) for i,j,k in zip(a,b,p))
                    if dot > RIGHT_COS*math.dist(a,p)*math.dist(b,p):
                        flags.append(["via-fork", (layer,net,p),
                                      [first["primitiveId"],second["primitiveId"]], nodes[p]])
            if len(arms) != 2:
                continue
            (a, first), (b, second) = arms
            cosine = sum((i-k)*(j-k) for i,j,k in zip(a,b,p))/(math.dist(a,p)*math.dist(b,p))
            ids = [first["primitiveId"], second["primitiveId"]]
            if cosine > RIGHT_COS:
                reason = "via-fork" if "via" in (nodes[a], nodes[b]) else "acute-return"
                flags.append([reason, (layer,net,p), ids, nodes[p]])
            elif abs(cosine) <= RIGHT_COS:
                flags.append(["contact-turn" if nodes[p] else "exposed-turn",
                              (layer,net,p), ids, nodes[p]])

        for start in sorted(stops):
            for neighbor, line in graph[start]:
                if line["primitiveId"] in visited:
                    continue
                points, ids = [start], []
                while line["primitiveId"] not in visited:
                    ids.append(line["primitiveId"])
                    visited.add(ids[-1])
                    points.append(neighbor)
                    if neighbor in stops:
                        break
                    left, right = graph[neighbor]
                    neighbor, line = right if left[1]["primitiveId"] == ids[-1] else left
                bends = 0
                for a,b,c in zip(points,points[1:],points[2:]):
                    if abs((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])) > .003*(math.dist(a,b)+math.dist(b,c)):
                        bends += 1
                if bends >= 3:
                    length = sum(map(math.dist,points,points[1:]))
                    flags.append(["multi-bend", (layer,net,start), ids,
                                  dict(end=points[-1], bends=bends, length_mil=round(length,3))])
    return flags


def via_review(vias):
    targets = {"signal": (0.4, 0.2), "power": (0.6, 0.3)}
    flags = []
    seen = set()
    for index, via in enumerate(vias):
        key = via.get("primitiveId")
        role = via.get("role")
        if not key or key in seen:
            flags.append(["via-id", index, key])
            continue
        seen.add(key)
        if role == "special":
            flags.append(["via-special", key])
            continue
        if role not in targets:
            flags.append(["via-role", key])
            continue
        measured = (via.get("viaDiameter"), via.get("holeDiameter"))
        if not all(type(x) in (int, float) and math.isfinite(x) and x > 0 for x in measured):
            flags.append(["via-source", key])
        elif any(abs(x - mm / 0.0254) > 0.001 for x, mm in zip(measured, targets[role])):
            flags.append(["via-size", key, dict(role=role, actual_mil=measured, target_mm=targets[role])])
    return flags


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--paths", action="store_true")
    mode.add_argument("--vias", action="store_true")
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text(encoding="utf-8-sig"))
    if args.vias:
        if not isinstance(data.get("Via"), list):
            parser.error("--vias requires a Via array")
        print(json.dumps(via_review(data["Via"]), ensure_ascii=False))
        raise SystemExit(0)
    if args.paths and not {"Pad", "Via"} <= data.keys():
        parser.error("--paths requires Pad and Via arrays for contact classification")
    print(json.dumps(path_review(data) if args.paths else inspect(data["Line"]), ensure_ascii=False))
