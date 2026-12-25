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

# Mosty wysuwane w Zachodnim Mahakamie. Kazdy kierunek ma osobna
# komende otwarcia. Klucze to stabilne internal_id (nie numery lokacji).
WAGON_BRIDGE_ACTIONS = {
    ("ie5702efe4", "i02649bd17"): "pociagnij line",  # 1380 -> 1419
    ("i02649bd17", "ie5702efe4"): "uderz w dzwon",  # 1419 -> 1380
    ("id585c5e0f", "i42eb9a32f"): "pociagnij line",  # 1137 -> 1549
    ("i42eb9a32f", "id585c5e0f"): "uderz w dzwon",  # 1549 -> 1137
}
WAGON_BRIDGE_ROOMS = {room for edge in WAGON_BRIDGE_ACTIONS for room in edge}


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
        # Wymusz postoj na wszystkich brzegach, zanim nastepny odcinek
        # zostanie uruchomiony. Most moze byc w tej chwili zamkniety.
        if "force_stop = true" in block or key in WAGON_BRIDGE_ROOMS:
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


def distances(graph, start):
    """Odleglosci w grafie skierowanym, w liczbie odcinkow."""
    dist, todo = {start: 0}, deque([start])
    while todo:
        u = todo.popleft()
        for v, _, _ in graph.get(u, ()):
            if v not in dist:
                dist[v] = dist[u] + 1
                todo.append(v)
    return dist


def maintenance(args):
    base, bank, max_walk, *targets = map(int, args)
    rooms, foot, ids, _ = load_map()
    wagon, _ = load_wagon(ids)
    if base not in wagon:
        print("#SHOWME {[Logistyka] Zajazd poza siecia wozowa.}")
        return
    print("#VARIABLE {wo_depot_ok} {1}")
    if bank in rooms and bank != base:
        there = find(rooms, foot, base, bank, False)
        back = find(rooms, foot, bank, base, False)
        if there is not None and back is not None:
            print("#SHOWME {[Logistyka] Bank: %d / %d krokow pieszo.}" % (len(there), len(back)))
            if max(len(there), len(back)) <= max_walk:
                print("#VARIABLE {wo_bank_ok} {1}")
            else:
                print("#SHOWME {[Logistyka] Bank za daleko od zajazdu.}")
        else:
            print("#SHOWME {[Logistyka] Brak pieszej trasy w obie strony.}")
    elif bank:
        print("#SHOWME {[Logistyka] Bank musi byc inna, znana lokacja.}")
    # Tylko cele w tej samej silnie spojnej skladowej co zajazd.
    reverse = {u: [] for u in wagon}
    for u, edges in wagon.items():
        for v, _, _ in edges:
            reverse[v].append((u, "", 1))
    out, into = distances(wagon, base), distances(reverse, base)
    reachable = out.keys() & into.keys()
    requested = set(targets) - {base}
    remaining = requested & reachable
    for target in sorted(requested - reachable):
        print("#SHOWME {[Logistyka] Pomijam cel %d: brak traktu w obie strony z zajazdu.}" % target)
    current, index = base, 0
    while remaining:
        dist = distances(wagon, current)
        target = min(remaining, key=lambda x: (dist[x], x))
        index += 1
        print("#VARIABLE {wo_tour_plan[%d]} {%d}" % (index, target))
        remaining.remove(target)
        current = target
    print("#VARIABLE {wo_tour_n} {%d}" % index)


def main():
    if len(sys.argv) >= 5 and sys.argv[1] == "maintenance":
        maintenance(sys.argv[2:])
        return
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
    bridge_actions = ({(ids[a], ids[b]): action
                       for (a, b), action in WAGON_BRIDGE_ACTIONS.items()
                       if a in ids and b in ids} if wagon else {})
    previous = start
    for i, (v, cmd) in enumerate(steps, 1):
        # Woz sam pokonuje zakrety na jednoznacznym dwukierunkowym trakcie.
        # Na rozgalezieniach i rozdrozu logicznym wymuszamy postoj.
        outgoing = graph.get(v, ())
        simple_road = len(outgoing) == 2 and any(dest == previous for dest, _, _ in outgoing)
        stop = wagon and v in force
        cross = wagon and (len(outgoing) > 2 or
                           (i < len(steps) and steps[i][1] != cmd and not simple_road))
        bridge = bridge_actions.get((previous, v), "")
        previous = v
        print("#VARIABLE {nav_steps[%d]} {{to}{%d}{cmd}{%s}{mask}{%d}{stop}{%d}{cross}{%d}{bridge}{%s}{bridge_bit}{%d}}" %
              (i, v, cmd, masks[v], int(stop), int(cross), bridge,
               BITS.get(cmd, 0) if bridge else 0))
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
