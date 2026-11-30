# Standing room on three corridors — the tables behind the SLC 2027 poster

> **Version:** 1 (2026-11-29) · **Method:** standing-room read from MiWay's own published occupancy status, joined to the fleet register by vehicle, weighted by riders aboard; the paired comparison matches scheduled runs that both bus lengths served · **Provenance:** the working notes, scripts and number-by-number audit live in the private project repo (`docs/poster/`, `docs/runs/`); this page carries the numbers and the arithmetic, with internal references removed.

**Window:** 17 August – 12 November 2026. Routes 109, 18 and 103.
**Question:** does the bus a rider is given decide how long they stand?

**Answer:** on these three corridors, yes — and it is decided by which vehicle is assigned, not
by how many riders turn up.

This page exists because a poster cannot carry its own tables. Every number the board prints is
below, with the arithmetic that produces it and the script that derives it. Where a table has a
weakness, the weakness is in the table rather than in a footnote.

---

## 1. Instrument and window

| quantity | value | how it is measured |
|---|---|---|
| snapshots archived | 511 | a collector polls the GTFS-Realtime feed every 30 seconds and stores each response whole |
| polls | 178,612 | one per vehicle per snapshot |
| observations | 38.5 million | one per vehicle per 11 m of travel, derived from observed positions |
| buses seen | 503 | 409 forty-foot (65 places, 33 seated) and 94 articulated (110 places, 52 seated) |
| standing-room | MiWay status 3 or above | the vendor's own label; no calibration factor of ours enters it |
| rider-time | weighted by riders aboard | a minute with 40 riders aboard counts 40 times a minute with one |

The join that makes this possible is the fleet register: feed vehicle ID → length, places, seats.
That register is the one input an agency must publish for the method to travel. MiWay publishes
vehicle positions and occupancy in real time; it does not publish per-vehicle capacity, so the
register is assembled from procurement records and cross-checked elsewhere in this repo (see
[the capacity findings](docs/findings/capacity-calibration-findings.md) for why no single fleet-wide constant is
fair).

## 2. The same run, two bus lengths — 228 scheduled runs

| measure | 40-foot bus | articulated bus | gap |
|---|---:|---:|---:|
| share of rider-time at standing-room | **22.92 %** | **3.50 %** | **19.42 points** |
| ratio (bootstrapped, trips as units, 10,000 resamples) | **6.56** | — | 95 % CI **4.38 – 10.42** |

- The unit is the **scheduled run**, not the poll: 228 runs that both a 40-foot and an articulated
  bus operated, on the same timetable, same stops, same direction.
- 153 of the 228 never register standing-room at all under either vehicle, so the gap is carried by
  a minority of runs rather than by a broad shift.
- The confidence interval brackets 1 by a wide margin, but it is a factor-of-two range: quote the
  19.4-point gap with it rather than the ratio alone.
- Derived by `poster_stats.py` from `occupancy_by_trip_bustype.csv` (both-types rule, `_all` columns).

## 3. Allocation, not demand — 1,994 runs

| quantity | value | derivation |
|---|---:|---|
| scheduled runs measured | 1,994 | every run on the three corridors in the window |
| runs reaching a quarter of rider-time at standing-room | **412** | `severity >= 0.25` |
| of those, ever served by an articulated bus | **44** (10.68 %) | `ever_artic == True` |
| 40-foot only | **368** | 412 − 44 |
| base rate, all runs | **200 of 1,994** (10.03 %) | `ever_artic == True` across every row |
| short-bus standing rider-minutes carried by those 44 runs | **93.4 %** | rider-minutes, summed over the 412 |

If crowding were about demand, the crowded runs would be the ones that get the long bus. They are
not: 89 % of the runs that reach a quarter standing-room never see an articulated vehicle in the
window, against a 10 % base rate for the fleet as a whole. That is the finding, and it is a
dispatch statement, not a demand statement.

Derived by `poster_fig1_allocation.py`, which prints
`{'runs': 1994, 'stood': 412, 'articulated': 44, 'share_pct': 10.68, 'base_pct': 10.03,
'base_articulated': 200}` on every run, so a re-cut of the input surfaces a disagreement instead of
silently redrawing a different figure.

## 4. It replicates per corridor

| corridor | matched runs | 40-foot | articulated |
|---|---:|---:|---:|
| route 109 (Meadowvale Express) | 67 | 21.22 % | 1.25 % |
| route 18 (Derry) | 39 | 24.65 % | 3.61 % |
| route 103 (Hurontario Express) | 122 | 23.72 % | 4.55 % |

Same direction on all three, with the corridor-level gap between 19.2 and 21.0 points. The pooled
figure is not an artefact of one busy corridor dominating the set.

## 5. Where it concentrates

| quantity | value |
|---|---:|
| cells (11 m each) on route 109 | 30,729 |
| readings | 1,511,448 |
| readings at standing-room | 99,459 |
| share of standing readings in the busiest 10 % of cells | **76.8 %** (printed as 77 / 23) |
| cells that never record a standing reading | **65.6 %** (10,570 of 30,729 ever do) |

Standing is not spread along the corridor. A tenth of it carries three-quarters of the standing
minutes, and two-thirds of the corridor never sees a standing reading at all. Anything that
"spreads the load" has to move riders between cells, not just between buses.

## 6. What would change the answer — robustness and its limits

| test | result |
|---|---|
| sensor suspects excluded (pre-registered rule: floor-stuck share above 30 %, under three of five buckets seen, or 55 % of rider-time at standing) | 23 of 482 reporting vehicles flagged; the pair then reads **23.3 % vs 3.3 %** |
| day-sign test (per date, is the short bus worse?) | short bus worse on **75 of 80 dates** |
| seat rule instead of the vendor label, k = 0.75, same 228 runs | **14.72 % vs 3.70 %** — same direction, smaller gap (11.0 points) |
| seat rule with two seats priced as unusable (strollers, carts, wheelchair bay) | **20.38 % vs 5.00 %** — moves toward the label, still below it |
| tighter rider-minute floor (500 rider-minutes) | 184 runs, **25.01 % vs 3.81 %** |
| hour matching, on the same 228 runs | gap holds |

Two limits are structural and are stated on the board rather than hidden here:

- **Voluntary standing is unmeasurable from this feed.** A rider standing by choice in a half-empty
  bus and a rider with no seat look identical to an occupancy sensor. The share is an exposure
  measure, not a count of people who could not sit.
- **The label fires near, not at, the seat boundary.** Status 3 corresponds to roughly 29 riders on
  a 33-seat bus at the shipped calibration (k = 0.75), and the crossover to the seats-fill rule sits
  at k ≈ 0.85, inside the calibration band this project carries (0.725 – 0.909). That is why the
  board prints the vendor's label as the headline and the seat rule as a clause with its k attached.
- **Coverage.** Of scheduled runs, **0.50 %** are verifiable absences (127 runs) and **7.0 %** sit in
  windows where no poll landed, so their occupancy is unknown. Uncovered windows are almost entirely
  inside blind polling rather than inside service failures.

## 7. Reproducing it

1. Poll `https://www.miway.ca/gtfsrt/` (vehicle positions + occupancy) every 30 seconds; store each
   response. One window of 88 days produces about 500 snapshots and 180,000 polls.
2. Resolve feed vehicle IDs to physical buses and their capacity, places and seat count.
3. Read standing-room as status 3 or above. Weight every reading by riders aboard.
4. Keep scheduled runs served by both a forty-foot and an articulated vehicle. Compare those runs
   only — that is what holds the riders constant and changes one thing.
5. Count runs, not riders, for the allocation claim: the 412 / 44 / 1,994 statement never touches
   the rider-time weighting.
6. Print the script's own counts on every render, so a re-cut input cannot drift from a caption.

Any agency with a mixed-length fleet, open GTFS-Realtime occupancy and a published capacity register
can run steps 1–6 in about a week.

## What these tables do not say

- **No injury is inferred.** Nothing here counts falls. The health framing rests on published
  injury-per-passenger-km risk for falls inside moving buses (Elvik 2019), not on this data.
- **No causality from demand.** The design compares runs that already went out under each vehicle
  type. It does not run a randomised assignment, and the 26 October withdrawal of articulated buses
  from route 18 is treated as a natural test with a post window of under three weeks, not as an
  experiment.
- **Three corridors are not a network.** The paired set is 228 of 1,994 runs on three routes.
- **The window is a school term.** 17 August – 12 November 2026 sits inside a teaching semester and
  contains holiday-service days; the school calendar and its bell-time tiers are part of the record
  and are checked before any week-over-week claim is made.
