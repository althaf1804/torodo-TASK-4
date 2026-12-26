"""Task 4: five metamorphic rules for Sahyatri trip search (SEARCH-SPEC.md).

Put this file in the kit folder and run:  python -m unittest test_relations -v
Searches are picked with a fixed seed. Set MR_SEED to try others.
A red test means the search broke a rule.
"""
import contextlib
import csv
import io
import json
import os
import random
import unittest
from pathlib import Path

import sahyatri_search
from sahyatri_search.__main__ import main

DATA = Path(sahyatri_search.__file__).resolve().parent.parent / "timetable"
SEED = int(os.environ.get("MR_SEED", "1"))
CASES = 60


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def search(origin, destination, date, *options):
    """Run the command line with --json and return the answer."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main([origin, destination, date, *options, "--json"])
    assert code == 0, out.getvalue()
    return json.loads(out.getvalue())


def everything(case, *options):
    """All results on one large page (no test search has more than 50)."""
    answer = search(*case[:3], *case[3], "--page-size", "50", *options)
    assert answer["total"] <= 50
    return answer["items"]


def pick_cases(at_least):
    """CASES different searches from real trips, each with `at_least` results."""
    city = {r["city_id"]: r["name"] for r in rows("cities.csv")}
    dates = [r["date"] for r in rows("calendar.csv") if r["searchable"] == "yes"]
    stops = {}
    for r in rows("stops.csv"):
        stops.setdefault(r["trip_id"], []).append((int(r["seq"]), city[r["city_id"]]))
    pairs = set()
    for route in stops.values():
        names = [name for _, name in sorted(route)]
        pairs.update((a, b) for i, a in enumerate(names) for b in names[i + 1:])
    candidates = [(a, b, d, extra) for a, b in sorted(pairs) for d in dates
                  for extra in ((), ("--allow-change",))]
    random.Random(SEED).shuffle(candidates)
    chosen = []
    for case in candidates:
        if len(everything(case)) >= at_least:
            chosen.append(case)
            if len(chosen) == CASES:
                break
    return chosen


SORT_ORDER = {  # the table in section 5.2
    "departure": lambda i: (i["departs_at"], i["price"], "+".join(i["trip_ids"])),
    "price": lambda i: (i["price"], i["departs_at"], "+".join(i["trip_ids"])),
    "duration": lambda i: (i["duration_min"], i["departs_at"], "+".join(i["trip_ids"])),
    "rating": lambda i: (-i["rating"], i["departs_at"], "+".join(i["trip_ids"])),
}


def ids(items):
    return [("+".join(i["trip_ids"]), i["price"]) for i in items]


class SearchRules(unittest.TestCase):
    def test_rule1_max_price(self):
        """4.3: a price limit keeps exactly the results priced at or below it."""
        for case in pick_cases(1):
            base = everything(case)
            for limit in (base[0]["price"], base[0]["price"] - 1):
                with self.subTest(seed=SEED, case=case, max_price=limit):
                    self.assertEqual(ids(everything(case, "--max-price", str(limit))),
                                     ids([i for i in base if i["price"] <= limit]))

    def test_rule2_min_seats(self):
        """4.4: min-seats keeps exactly the results with that many seats left."""
        for case in pick_cases(1):
            base = everything(case)
            for seats in range(2, 7):
                with self.subTest(seed=SEED, case=case, min_seats=seats):
                    self.assertEqual(ids(everything(case, "--min-seats", str(seats))),
                                     ids([i for i in base if i["seats_left"] >= seats]))

    def test_rule3_bus_type(self):
        """4.1: a bus type keeps exactly the results where every ride has that type."""
        for case in pick_cases(1):
            base = everything(case)
            for bus in sahyatri_search.BUS_TYPES:
                with self.subTest(seed=SEED, case=case, bus_type=bus):
                    self.assertEqual(
                        ids(everything(case, "--bus-type", bus)),
                        ids([i for i in base if all(leg["bus_type"] == bus for leg in i["legs"])]))

    def test_rule4_sort(self):
        """5.2: sorting only changes the order, and the order follows the table."""
        for case in pick_cases(2):
            base = everything(case)
            for sort, key in SORT_ORDER.items():
                with self.subTest(seed=SEED, case=case, sort=sort):
                    got = everything(case, "--sort", sort)
                    self.assertEqual(ids(got), ids(sorted(base, key=key)))

    def test_rule5_pages(self):
        """5.3: reading every page in turn gives the full list exactly once."""
        for case in pick_cases(2):
            base = everything(case)
            for size in (1, 2):
                with self.subTest(seed=SEED, case=case, page_size=size):
                    seen = []
                    for page in range(1, (len(base) + size - 1) // size + 1):
                        seen += search(*case[:3], *case[3], "--page-size", str(size),
                                       "--page", str(page))["items"]
                    self.assertEqual(ids(seen), ids(base))


if __name__ == "__main__":
    unittest.main()
