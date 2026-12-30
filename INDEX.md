# Index

| Claim | Harness case(s) | Source |
| --- | --- | --- |
| Quorum sizing ceilings | quorum80-n1/n4/n5/n10/n35/n100, quorum67-n3/n10/n100, quorum-monotonic, fault-tolerance-80 | harness.py model |
| Quorum intersection bounds | intersection-80-of-100, intersection-67-of-100, intersection-majority, intersection-empty-possible | harness.py arithmetic |
| Close-time rounding | close-round-down, close-round-half-up, close-round-up, close-round-exact, close-round-coarse | src/xrpld/consensus/ConsensusParms.h:102 at pin 0085a1ff885d6a446369cf73a4430f75af22be55 |
| Timing budgets | timing-window, timing-min-close-vs-consensus, timing-ratio, avalanche-cutoffs-increasing, rounds-per-hour-min, rounds-per-hour-max-time | ConsensusParms.h:86-87, :95-96, :99 at pin |
| Latency percentiles | latency-p50, latency-p90, latency-p100, latency-order-independent | harness.py model sample |
| Clock-skew tolerance | skew-within, skew-boundary, skew-beyond | harness.py model |
| Upstream pin resolves | logs/upstream-pin.log | verify_upstream.sh |
