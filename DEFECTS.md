# Task 4: Metamorphic Testing of Trip Search

## Defect 1: results disappear when there is more than one page (rule 5)

**Command:**

```
python -m sahyatri_search Belagavi Bengaluru 2027-01-11 --page-size 1
```

**Expected (section 5.3):** page 1 of 2 holds the first result, trip SY-7658.

**Got:** "2 result(s), page 1 of 2" and no result at all. Page 2 shows SY-5217, so SY-7658 cannot be seen on any page.

**Effect:** every page except the last loses its final result. With the default page size of 10, this happens when there are more than 10 results, and passengers never see those buses.

## Defect 2: the price limit shows a bus that costs more than the limit (rule 1)

**Command:**

```
python -m sahyatri_search Belagavi Bengaluru 2027-01-13 --max-price 1000
```

**Expected (section 4.3):** no result, because the only bus costs Rs 1001 with the surcharge.

**Got:** SY-5217 at Rs 1001.

**Effect:** on surcharge dates, a passenger who sets a budget is shown buses above it. For direct buses, the filter appears to compare the price before the surcharge.
