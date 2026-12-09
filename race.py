"""Prime races: how often does one residue class hold more primes than another?

    python race.py                 # 3 mod 4 against 1 mod 4, up to 10^6
    python race.py 3 2 1 10000000  # 2 mod 3 against 1 mod 3, up to 10^7
"""

import sys
from dataclasses import dataclass, field
from math import gcd, log

from primes import primes_up_to


@dataclass
class Race:
    q: int
    a: int
    b: int
    limit: int
    count_a: int = 0
    count_b: int = 0
    # Primes at which b goes from level or behind to strictly ahead of a.
    b_takes_lead: list = field(default_factory=list)
    # Measure of {2 <= x <= limit : a is strictly ahead} under dx/x, over the
    # measure of [2, limit]. A finite-range stand-in for logarithmic density.
    log_share_a: float = 0.0

    @property
    def lead(self):
        return self.count_a - self.count_b


def run_race(q, a, b, limit, primes=None, on_prime=None):
    """Race primes = a (mod q) against primes = b (mod q) up to `limit`.

    `on_prime(p, lead)` is called after each prime belonging to either class.
    """
    a, b = a % q, b % q
    if a == b or gcd(a, q) != 1 or gcd(b, q) != 1:
        raise ValueError("a and b must be different classes coprime to q")
    if limit <= 2:
        raise ValueError("limit must be greater than 2")

    race = Race(q, a, b, limit)
    count_a = count_b = 0
    ahead_since = None
    measure = 0.0
    for p in primes_up_to(limit) if primes is None else primes:
        r = p % q
        if r == a:
            count_a += 1
            if count_a == count_b + 1:
                ahead_since = p
        elif r == b:
            count_b += 1
            if count_a == count_b:
                measure += log(p / ahead_since)
                ahead_since = None
            elif count_b == count_a + 1:
                race.b_takes_lead.append(p)
        else:
            continue
        if on_prime:
            on_prime(p, count_a - count_b)

    if ahead_since is not None:
        measure += log(limit / ahead_since)
    race.count_a, race.count_b = count_a, count_b
    race.log_share_a = measure / log(limit / 2)
    return race


def main(argv):
    q, a, b, limit = (int(x) for x in argv) if argv else (4, 3, 1, 10**6)
    r = run_race(q, a, b, limit)
    print(f"Primes up to {limit:,}")
    print(f"  {a} mod {q}: {r.count_a:,}")
    print(f"  {b} mod {q}: {r.count_b:,}")
    print(f"  {a} mod {q} leads for {r.log_share_a:.2%} of the range (log scale)")
    print(f"  {b} mod {q} takes the lead {len(r.b_takes_lead)} times", end="")
    print(f", first at {r.b_takes_lead[0]:,}" if r.b_takes_lead else "")


if __name__ == "__main__":
    main(sys.argv[1:])
