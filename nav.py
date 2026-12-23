#!/usr/bin/env python3
"""Jedno wywolanie na trase; brak serwera i zaleznosci Python."""
from pathlib import Path
from collections import deque
import heapq
import re
import sys

ROOT = Path(__file__).resolve().parent
DIR = dict(zip("north northeast east southeast south southwest west northwest up down".split(),
               "n ne e se s sw w nw u d".split()))
BITS = {d: 1 << i for i,d in enumerate(DIR.values())}
FIELD = re.compile(r"\{([^{}]*)\}")
SAFE_CMD = re.compile(r"[\wąćęłńóśźżĄĆĘŁŃÓŚŹŻ .,'!?()-]+")
ROOM = re.compile(r'^    \["(i[0-9a-f]+)"\] = \{\n(.*?)^    \},?\s*$', re.M | re.S)
EDGE = re.compile(r'^        (\w+) = "(i[0-9a-f]+)",?\s*$', re.M)


def load_map():
    rooms, graph, ids, masks = {}, {}, {}, {}
    rid = None
    blocked = set()
    with (ROOT / "arkadia-ruch.tin").open(encoding="utf-8") as file:
        for line in file:
            hit = re.match(r"^#VARIABLE \{ark_(?:block|skip)\[([0-9]+)\]\[([^\]]+)\]", line)
            if hit:
                blocked.add((int(hit[1]), hit[2]))
    with (ROOT / "arkadia.map").open(encoding="utf-8") as f:
        for line in f:
            if line.startswith("R "):
                values = FIELD.findall(line)
                rid = int(values[0])
                rooms[rid] = (int(values[1]), float(values[10]))
                if values[11]:
                    ids[values[11]] = rid
                graph[rid], masks[rid] = [], 0
            elif line.startswith("E ") and rid is not None:
                to, name, cmd, _, flags, _, weight, _, _ = FIELD.findall(line)
                masks[rid] |= BITS.get(DIR.get(name, name), 0)
                if not int(flags) & 2 and SAFE_CMD.fullmatch(cmd) and (rid, name) not in blocked:
                    graph[rid].append((int(to), cmd, float(weight)))
    return rooms, graph, ids, masks


def load_wagon(ids):
    raw = (ROOT / "woz_routes.lua").read_text(encoding="utf-8")
    rows = {key: block for key, block in ROOM.findall(raw)
            if re.search(r"^      wagon = true,", block, re.M) and key in ids}
    graph, force = {}, set()
    for key, block in rows.items():
        rid = ids[key]
        if "force_stop = true" in block:
            force.add(rid)
        graph[rid] = [(ids[target], DIR[direction], 1)
                      for direction, target in EDGE.findall(block)
                      if direction in DIR and target in rows]
    return graph, force


def resolve(value, ids):
    if value.isascii() and value.isdigit():
        return int(value)
    return ids.get(value, 0)


def find(rooms, graph, start, end, wagon):
    parent = {}
    if wagon:
        todo, visited = deque([start]), {start}
        while todo:
            u = todo.popleft()
            if u == end:
                break
            for v, cmd, _ in graph.get(u, ()):
                if v not in visited:
                    visited.add(v)
                    parent[v] = (u, cmd)
                    todo.append(v)
        else:
            return None
    else:
        todo, dist = [(0, start)], {start: 0}
        while todo:
            cost, u = heapq.heappop(todo)
            if cost != dist[u]:
                continue
            if u == end:
                break
            for v, cmd, weight in graph.get(u, ()):
                if v not in rooms or rooms[v][0] & 1:
                    continue
                new = cost + weight * rooms[v][1]
                if new < dist.get(v, float("inf")):
                    dist[v] = new
                    parent[v] = (u, cmd)
                    heapq.heappush(todo, (new, v))
        else:
            return None
    steps, v = [], end
    while v != start:
        u, cmd = parent[v]
        steps.append((v, cmd))
        v = u
    return steps[::-1]


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        target = sys.argv[2]
        if target.isascii() and target.isdigit():
            prefix = "R {" + target + "}"
            with (ROOT / "arkadia.map").open(encoding="utf-8") as file:
                if any(line.startswith(prefix) for line in file):
                    print("#VARIABLE {nav_short_valid} {1}")
        return
    if len(sys.argv) == 4 and sys.argv[1] == "quote":
        _, start_text, target_text = sys.argv[1:]
        rooms, _, ids, _ = load_map()
        graph, _ = load_wagon(ids)
        start, target = resolve(start_text, ids), resolve(target_text, ids)
        if start in graph and target in graph:
            steps = find(rooms, graph, start, target, True)
            if steps is not None:
                print("#VARIABLE {wo_quote_id} {%d}" % target)
                print("#VARIABLE {wo_quote_steps} {%d}" % len(steps))
                print("#VARIABLE {wo_quote_ok} {1}")
        return
    mode, start_text, target_text = sys.argv[1:]
    rooms, graph, ids, masks = load_map()
    start, target = resolve(start_text, ids), resolve(target_text, ids)
    wagon = mode == "woz"
    force = set()
    if start not in rooms or target not in rooms:
        raise ValueError("Nieznany ID startu lub celu.")
    if wagon:
        graph, force = load_wagon(ids)
        if start not in graph or target not in graph:
            raise ValueError("Start lub cel poza zapisana siecia wozowa.")
    steps = find(rooms, graph, start, target, wagon)
    if steps is None:
        raise ValueError("Brak dostepnej trasy.")
    print("#VARIABLE {nav_plan_target} {%d}" % target)
    print("#VARIABLE {nav_plan_n} {%d}" % len(steps))
    previous = start
    for i, (v, cmd) in enumerate(steps, 1):
        # Woz sam pokonuje zakrety na jednoznacznym dwukierunkowym trakcie.
        # Na rozgalezieniach i rozdrozu logicznym wymuszamy postoj.
        outgoing = graph.get(v, ())
        simple_road = len(outgoing) == 2 and any(dest == previous for dest, _, _ in outgoing)
        stop = wagon and v in force
        cross = wagon and (len(outgoing) > 2 or
                           (i < len(steps) and steps[i][1] != cmd and not simple_road))
        previous = v
        print("#VARIABLE {nav_steps[%d]} {{to}{%d}{cmd}{%s}{mask}{%d}{stop}{%d}{cross}{%d}}" %
              (i, v, cmd, masks[v], int(stop), int(cross)))
    print("#VARIABLE {nav_plan_ok} {1}")


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        # Fixed errors only, never execute external strings.
        print("#SHOWME {[Chodzik] %s}" % str(exc) if str(exc) in (
            "Nieznany ID startu lub celu.", "Start lub cel poza zapisana siecia wozowa.", "Brak dostepnej trasy.")
              else "#SHOWME {[Chodzik] Blad danych trasy.}")
    except Exception:
        print("#SHOWME {[Chodzik] Blad odczytu mapy lub bazy wozowej.}")
