# Task 4: Metamorphic Testing of Trip Search

## Can this search go live?

**No.** Three of the five rules fail. Buses disappear from result pages, and the price limit lets through buses that cost more than the limit, including on the Sankranti peak dates. Both must be fixed and the tests run again.

**Also seen, to be fixed or reported:**

- **Seat count (section 3.4), serious.** `python -m sahyatri_search Belagavi Bengaluru 2027-01-13` shows 14 seats. The three legs of SY-5217 have 14, 7 and 5 free, so it should show 5. I found this by checking `tools/show_trip.py`; none of the five rules can catch it.
- **Price sort (section 5.2), the third failing rule.** `python -m sahyatri_search Bengaluru Chennai 2027-01-11 --sort price` lists the 15:20 bus before the 14:00 bus at the same price.
- **Time window (section 4.2).** `python -m sahyatri_search Bengaluru Belagavi 2027-01-11 --window evening` includes a 21:00 bus, which belongs to `night`.

## What I did not test

I did not write tests for departure windows, city aliases, journeys with a change of bus (waiting time and next-day connections), refused searches, or a changed timetable. The five rules compare the search with itself, so a value that is wrong in the same way every time, such as the seat count, passes them. Rules 2 and 3 passing does not prove those filters are correct. No search tested had more than 50 results.
