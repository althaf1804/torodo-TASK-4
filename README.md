# Task 4: Metamorphic Testing of Trip Search

- Tests: [test_relations.py](test_relations.py)
- Test output: [test_output.txt](test_output.txt)
- [Defect reports](DEFECTS.md)
- [Release decision](DECISION.md)

## Five rules

| # | Rule | SEARCH-SPEC.md | Searches that broke it (seed 1) |
|---|---|---|---|
| 1 | With `--max-price P`, the results are exactly those of the search without a limit that cost P or less. | 4.3 | 30 of 60 |
| 2 | With `--min-seats N`, the results are exactly those with at least N seats left. | 4.4 | 0 of 60 |
| 3 | With `--bus-type T`, the results are exactly those where every ride has type T. | 4.1 | 0 of 60 |
| 4 | `--sort` keeps the same results and only changes their order, following the sort table. | 5.2 | 24 of 60 |
| 5 | Reading all pages gives the full list once, whatever the page size. | 5.3 | 60 of 60 |

Each test picks 60 different searches in a loop from real trips in the timetable.

## How to run

Copy `test_relations.py` into the task kit folder (next to `sahyatri_search`), then run:

```
python -m unittest test_relations -v
```

Three tests fail because the search breaks those rules. Set the environment variable `MR_SEED` to choose other searches.

| Seed | Rule 1 | Rule 2 | Rule 3 | Rule 4 | Rule 5 |
|---|---|---|---|---|---|
| 1 | 30 | 0 | 0 | 24 | 60 |
| 2 | 26 | 0 | 0 | 16 | 60 |
| 3 | 30 | 0 | 0 | 15 | 60 |
