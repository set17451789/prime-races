import sys
import unittest
from math import isqrt, log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from primes import primes_up_to, small_primes
from race import run_race


def trial_division(n):
    return [m for m in range(2, n + 1) if all(m % d for d in range(2, isqrt(m) + 1))]


class PrimeTests(unittest.TestCase):
    def test_every_small_limit_and_segment_size(self):
        for n in range(0, 300):
            expected = trial_division(n)
            self.assertEqual(small_primes(n), expected)
            for span in (1, 2, 7, 50):
                self.assertEqual(list(primes_up_to(n, span)), expected, (n, span))

    def test_prime_count_to_one_million(self):
        self.assertEqual(sum(1 for _ in primes_up_to(10**6)), 78498)


class RaceTests(unittest.TestCase):
    def test_counts_mod_4(self):
        r = run_race(4, 3, 1, 10**6)
        self.assertEqual((r.count_a, r.count_b), (39322, 39175))

    def test_first_lead_changes_mod_4(self):
        # Leech (1957): 26861 is the first; the second run begins at 616841.
        leads = run_race(4, 3, 1, 10**6).b_takes_lead
        self.assertEqual(leads[:2], [26861, 616841])

    def test_log_share_matches_direct_sum(self):
        limit = 30000
        lead, total = 0, 0.0
        primes = set(small_primes(limit))
        for x in range(2, limit):
            if x in primes and x > 2:
                lead += 1 if x % 4 == 3 else -1
            if lead > 0:
                total += log((x + 1) / x)
        self.assertAlmostEqual(run_race(4, 3, 1, limit).log_share_a, total / log(limit / 2), places=9)

    def test_no_lead_for_1_mod_3(self):
        # The first is at 608,981,813,029, far beyond this range.
        self.assertEqual(run_race(3, 2, 1, 10**6).b_takes_lead, [])

    def test_rejects_bad_classes(self):
        for q, a, b in ((4, 2, 1), (4, 1, 5)):
            with self.assertRaises(ValueError):
                run_race(q, a, b, 100)


if __name__ == "__main__":
    unittest.main()
