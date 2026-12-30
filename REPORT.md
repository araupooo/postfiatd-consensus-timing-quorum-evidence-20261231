# Consensus timing and quorum intersection mathematics

## Scope and limits

This repository contains a standard-library-only Python model of consensus timing budgets, quorum sizing, quorum intersection bounds, close-time rounding, validation-latency percentiles, and clock-skew tolerance. It does not execute postfiatd, does not observe any live validator network, and its latency samples and skew tolerance are model inputs, not measurements.

## Pinned upstream citations

Pinned commit: `0085a1ff885d6a446369cf73a4430f75af22be55` (postfiatorg/postfiatd). `verify_upstream.sh` checks that this commit resolves through the GitHub API.

- `src/xrpld/consensus/ConsensusParms.h:86-87` at the pin: `minCONSENSUS_TIME` is 1950ms (minimum time to spend in consensus).
- `src/xrpld/consensus/ConsensusParms.h:95-96` at the pin: `maxCONSENSUS_TIME` is 15s (maximum time to spend in consensus).
- `src/xrpld/consensus/ConsensusParms.h:99` at the pin: `minCLOSE_TIME` is 2s (minimum time a ledger stays open).
- `src/xrpld/consensus/ConsensusParms.h:102` at the pin: `ledgerGRANULARITY` is 1s (close-time rounding granularity).

Pinned blob: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/consensus/ConsensusParms.h#L90-L110

## Claims checked by harness.py

1. Quorum sizing (model): quorum is the ceiling of the threshold fraction — at 80%, set sizes 1/4/5/10/35/100 need 1/4/4/8/28/80; at 67%, sizes 3/10/100 need 3/7/67. Quorum size is non-decreasing in set size, and an 80% quorum of 100 tolerates 20 absent validators.
2. Intersection bounds: any two quorums of size q from n validators intersect in at least max(0, 2q-n) — 60 for two 80-quorums of 100, 34 for two 67-quorums of 100, 2 for two 6-of-10 majorities, and possibly 0 for two 5-of-10 sets. This is the arithmetic core of quorum safety: higher thresholds buy larger guaranteed overlap at the cost of liveness under absence.
3. Close-time rounding at the pinned 1s granularity (half-up model): 10.4s rounds to 10s, 10.5s to 11s, 10.6s to 11s, exact seconds are unchanged; a coarser 10s granularity example rounds 17s to 20s.
4. Timing budgets from pinned constants: the consensus window spans 1950..15000ms (13050ms wide, max/min ratio 100/13); minimum close time exceeds minimum consensus time by 50ms; at the 2s minimum close, at most 1800 closes per hour are possible, while 15s rounds give a 240-per-hour floor. Avalanche-style percentage cutoffs in the model (50, 65, 70, 95) are strictly increasing.
5. Latency percentiles (model sample): nearest-rank p50/p90/p100 of the sample are 150/260/300ms, independent of sample order.
6. Clock-skew tolerance (model): skew within tolerance and exactly at the boundary is accepted; one millisecond beyond is rejected.

## Guidance derived from the model

- State quorum rules as ceilings with explicit set-size tables; fractional thresholds hide small-set behavior (an 80% quorum of 4 is all 4).
- Quote intersection bounds alongside thresholds when reasoning about safety under conflicting quorums.
- Keep close-time granularity in the timing budget: rounding can shift effective close times by up to half a granularity step.
- Report latency as percentiles with the rank method named; means hide tail behavior that consensus timing must absorb.

## Reproduction

Run `python3 harness.py`. Expected final lines: a `cases=... passed=... failed=0` summary, a full 64-hex-character `results_sha256=...`, and `HARNESS OK`. Unedited output is preserved in `logs/harness.log` after the generate-evidence workflow runs.
