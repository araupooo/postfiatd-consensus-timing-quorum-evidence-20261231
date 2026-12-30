# Stdlib-only model of consensus timing and quorum mathematics.
# It does not execute postfiatd. Timing constants cited in
# REPORT.md mirror ConsensusParms.h at the pinned commit;
# thresholds and latency samples are model inputs.
import hashlib
import math
from fractions import Fraction

MIN_CONSENSUS_MS = 1950
MAX_CONSENSUS_MS = 15000
MIN_CLOSE_MS = 2000
GRANULARITY_S = 1
AVALANCHE_CUTOFFS = [50, 65, 70, 95]

def quorum(n, pct):
    return math.ceil(Fraction(pct, 100) * n)

def intersection_bound(n, q):
    return max(0, 2 * q - n)

def round_close_time(t_seconds, granularity=GRANULARITY_S):
    return int(math.floor(t_seconds / granularity + 0.5)) * granularity

def percentile_nearest_rank(samples, pct):
    ordered = sorted(samples)
    rank = max(1, math.ceil(Fraction(pct, 100) * len(ordered)))
    return ordered[rank - 1]

def within_skew(local_ms, remote_ms, tolerance_ms):
    return abs(local_ms - remote_ms) <= tolerance_ms

cases = []
def check(name, ok, detail):
    cases.append((name, bool(ok), detail))

for n, expected in [(1, 1), (4, 4), (5, 4), (10, 8), (35, 28), (100, 80)]:
    check('quorum80-n%d' % n, quorum(n, 80) == expected, 'ceil(80%% of %d)=%d' % (n, expected))
for n, expected in [(3, 3), (10, 7), (100, 67)]:
    check('quorum67-n%d' % n, quorum(n, 67) == expected, 'ceil(67%% of %d)=%d' % (n, expected))
check('intersection-80-of-100', intersection_bound(100, quorum(100, 80)) == 60, 'two 80-quorums of 100 intersect in at least 60')
check('intersection-67-of-100', intersection_bound(100, quorum(100, 67)) == 34, 'two 67-quorums of 100 intersect in at least 34')
check('intersection-majority', intersection_bound(10, quorum(10, 51)) == 2, 'two 6-of-10 majorities intersect in at least 2')
check('intersection-empty-possible', intersection_bound(10, 5) == 0, 'two 5-of-10 sets may be disjoint')
check('quorum-monotonic', all(quorum(n, 80) <= quorum(n + 1, 80) for n in range(1, 200)), 'quorum size non-decreasing in set size')
check('fault-tolerance-80', 100 - quorum(100, 80) == 20, '80%% quorum of 100 tolerates 20 absent')
check('close-round-down', round_close_time(10.4) == 10, '10.4s rounds to 10s at 1s granularity')
check('close-round-half-up', round_close_time(10.5) == 11, '10.5s rounds to 11s (half up, model)')
check('close-round-up', round_close_time(10.6) == 11, '10.6s rounds to 11s')
check('close-round-exact', round_close_time(42.0) == 42, 'exact second unchanged')
check('close-round-coarse', round_close_time(17, 10) == 20, '17s rounds to 20s at 10s granularity (model)')
check('timing-window', MAX_CONSENSUS_MS - MIN_CONSENSUS_MS == 13050, 'consensus window 1950..15000ms spans 13050ms')
check('timing-min-close-vs-consensus', MIN_CLOSE_MS > MIN_CONSENSUS_MS, 'min close 2000ms exceeds min consensus 1950ms by 50ms')
check('timing-ratio', Fraction(MAX_CONSENSUS_MS, MIN_CONSENSUS_MS) == Fraction(100, 13), 'max/min consensus time ratio = 100/13')
check('avalanche-cutoffs-increasing', AVALANCHE_CUTOFFS == sorted(AVALANCHE_CUTOFFS) and len(set(AVALANCHE_CUTOFFS)) == 4, 'cutoffs 50<65<70<95 strictly increasing')
samples = [120, 95, 210, 180, 150, 300, 260, 140, 110, 190]
check('latency-p50', percentile_nearest_rank(samples, 50) == 150, 'nearest-rank p50 of sample = 150ms')
check('latency-p90', percentile_nearest_rank(samples, 90) == 260, 'nearest-rank p90 of sample = 260ms')
check('latency-p100', percentile_nearest_rank(samples, 100) == 300, 'p100 = max sample 300ms')
check('latency-order-independent', percentile_nearest_rank(list(reversed(samples)), 90) == 260, 'percentile independent of sample order')
check('skew-within', within_skew(10000, 10400, 500), '400ms skew within 500ms tolerance')
check('skew-boundary', within_skew(10000, 10500, 500), '500ms skew at tolerance boundary accepted')
check('skew-beyond', not within_skew(10000, 10501, 500), '501ms skew beyond tolerance rejected')
check('rounds-per-hour-min', 3600000 // MIN_CLOSE_MS == 1800, 'at 2s min close, at most 1800 closes/hour (bound)')
check('rounds-per-hour-max-time', 3600000 // MAX_CONSENSUS_MS == 240, 'at 15s max consensus, 240 rounds/hour floor')

lines = []
passed = 0
for name, ok, detail in cases:
    lines.append('case %s %s %s' % (name, 'PASS' if ok else 'FAIL', detail))
    passed += 1 if ok else 0
body = '\n'.join(lines) + '\n'
print(body, end='')
print('cases=%d passed=%d failed=%d' % (len(cases), passed, len(cases) - passed))
print('results_sha256=' + hashlib.sha256(body.encode()).hexdigest())
print('HARNESS OK' if passed == len(cases) else 'HARNESS FAIL')
