"""Segmented sieve of Eratosthenes, standard library only."""

from itertools import compress
from math import isqrt


def small_primes(n):
    """All primes <= n, as a list."""
    if n < 2:
        return []
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\0\0"
    for p in range(2, isqrt(n) + 1):
        if sieve[p]:
            sieve[p * p :: p] = bytes(len(range(p * p, n + 1, p)))
    return list(compress(range(n + 1), sieve))


def primes_up_to(n, span=1 << 21):
    """Yield every prime <= n in order, sieving `span` odd numbers at a time."""
    if n < 2:
        return
    yield 2
    base = small_primes(isqrt(n))[1:]  # 2 is handled by only storing odds
    lo = 3
    while lo <= n:
        size = min(span, (n - lo) // 2 + 1)  # seg[i] represents lo + 2i
        seg = bytearray([1]) * size
        top = lo + 2 * (size - 1)
        for p in base:
            if p * p > top:
                break
            start = max(p * p, (lo + p - 1) // p * p)
            if start % 2 == 0:
                start += p
            i = (start - lo) // 2
            if i < size:
                seg[i::p] = bytes(len(range(i, size, p)))
        yield from compress(range(lo, top + 1, 2), seg)
        lo += 2 * size
