#!/usr/bin/env python3
"""Liczebniki z komunikatu 'Doliczyles sie' i lokalny dziennik uslug."""

from collections import defaultdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import unicodedata

LOG = Path(__file__).resolve().with_name("woznica-statystyki.jsonl")
UNITS = (
    "zero|jednej jedna jeden jednego|dwoch dwa dwie|trzech trzy|czterech cztery|"
    "pieciu piec|szesciu szesc|siedmiu siedem|osmiu osiem|dziewieciu dziewiec|"
    "dziesieciu dziesiec|jedenastu jedenascie|dwunastu dwanascie|"
    "trzynastu trzynascie|czternastu czternascie|pietnastu pietnascie|"
    "szesnastu szesnascie|siedemnastu siedemnascie|osiemnastu osiemnascie|"
    "dziewietnastu dziewietnascie"
)
TENS = (
    "dwudziestu dwadziescia|trzydziestu trzydziesci|czterdziestu czterdziesci|"
    "piecdziesieciu piecdziesiat|szescdziesieciu szescdziesiat|"
    "siedemdziesieciu siedemdziesiat|osiemdziesieciu osiemdziesiat|"
    "dziewiecdziesieciu dziewiecdziesiat"
)
HUNDREDS = (
    "stu sto|dwustu dwiescie|trzystu trzysta|czterystu czterysta|"
    "pieciuset piecset|szesciuset szescset|siedmiuset siedemset|"
    "osmiuset osiemset|dziewieciuset dziewiecset"
)
WORDS = {word: n for n, forms in enumerate(UNITS.split("|")) for word in forms.split()}
WORDS.update({word: n * 10 for n, forms in enumerate(TENS.split("|"), 2)
              for word in forms.split()})
WORDS.update({word: n * 100 for n, forms in enumerate(HUNDREDS.split("|"), 1)
              for word in forms.split()})


def ascii_polish(value):
    return "".join(c for c in unicodedata.normalize("NFD", value.lower().replace("ł", "l"))
                   if not unicodedata.combining(c))


def parse_count(value):
    value = ascii_polish(value.strip())
    if re.fullmatch(r"[0-9]+", value):
        return int(value)
    total = group = 0
    last = 1000
    thousands = False
    for word in value.split():
        if word in ("tysiac", "tysiaca", "tysiace", "tysiecy"):
            if thousands:
                raise ValueError("Powtorzony tysiac")
            total = (group or 1) * 1000
            group, last, thousands = 0, 1000, True
            continue
        n = WORDS[word]
        if n >= last or last < 20:
            raise ValueError("Niepoprawny liczebnik")
        group += n
        last = n
    if not value:
        raise ValueError("Pusty wynik")
    return total + group


def record(args):
    event, client, mode, start, goal, amount, steps, minutes, result = args
    if event not in ("payment", "ride", "end"):
        raise ValueError("Nieznany wpis")
    if mode not in ("kurs", "czas") or not re.fullmatch(r"[a-zA-ZąćęłńóśźżĄĆĘŁŃÓŚŹŻ -]+", client):
        raise ValueError("Nieznany klient lub tryb")
    row = dict(time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
               event=event, client=client, mode=mode, start=int(start), goal=int(goal),
               amount=int(amount), steps=int(steps), minutes=int(minutes), result=result)
    with LOG.open("a", encoding="utf-8") as file:
        file.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("ok")


def stats():
    if not LOG.exists():
        print("Brak zapisanych uslug.")
        return
    totals = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    with LOG.open(encoding="utf-8") as file:
        for line in file:
            item = json.loads(line)
            row = totals[item["client"]]
            if item["event"] == "payment":
                row[1] += 1
                row[2] += item["mode"] == "czas"
                row[3] += item["amount"]
                row[5] += item["minutes"]
            elif item["event"] == "ride":
                row[0] += 1
                row[4] += item["steps"]
    print("Klient | Kursy | Oplacone zlecenia | Wynajmy | Wplywy (mdz) | Odcinki | Minuty")
    for client, row in sorted(totals.items()):
        rides, orders, rentals, money, steps, minutes = row
        print(f"{client} | {rides} | {orders} | {rentals} | {money} | {steps} | {minutes}")


if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "count":
            print(parse_count(sys.argv[2]))
        elif sys.argv[1:] == ["stats"]:
            stats()
        elif len(sys.argv) == 11 and sys.argv[1] == "record":
            record(sys.argv[2:])
        else:
            raise ValueError("Nieznane polecenie")
    except (OSError, ValueError, KeyError) as exc:
        print("error")
        print(str(exc), file=sys.stderr)
        sys.exit(1)
