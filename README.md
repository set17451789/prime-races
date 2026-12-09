# Prime races: Chebyshev's bias

Apart from 2, every prime leaves remainder 1 or 3 when divided by 4. Count the
primes of each kind as you move up the number line and you have a race:

| Up to | 3 mod 4 | 1 mod 4 |
|---:|---:|---:|
| 1,000,000 | 39,322 | 39,175 |
| 100,000,000 | 2,880,950 | 2,880,504 |

Dirichlet's theorem and the prime number theorem for arithmetic progressions say
the two counts are equal in the limit: their ratio tends to 1. Yet in 1853
Chebyshev noticed that **3 mod 4 is almost always ahead**. This project measures
that bias and explains where it comes from.

![Normalized lead of 3 mod 4 from a thousand to a hundred million](results/normalized.svg)

## Upsets happen

The first time 1 mod 4 leads is at 26,861. The next prime, 26,863, is 3 mod 4 and
ties the race again.

![The lead of 3 mod 4 around 26,861](results/first_upset.svg)

Littlewood proved in 1914 that the lead changes hands infinitely often. So the
bias is not "3 mod 4 always wins" but "3 mod 4 wins most of the time".

## Why there is a bias

Let χ(n) be 1 if n ≡ 1 (mod 4), −1 if n ≡ 3 (mod 4), and 0 if n is even. The lead
of 3 mod 4 is

$$D(x) = \pi(x;4,3) - \pi(x;4,1) = -\sum_{p \le x} \chi(p).$$

The analysis naturally controls a sum over *prime powers*, where $p^k$ has weight
$1/k$:

$$S(x) = \sum_{p^k \le x} \frac{\chi(p^k)}{k}.$$

The square of any odd prime is 1 mod 4, so χ(p²) = 1. Squares therefore always
count for the 1 mod 4 side, and they add about $\tfrac12\pi(\sqrt x) \approx \sqrt x/\log x$
to S(x). Separating them out (cubes and higher are negligible) gives

$$D(x) \approx \frac{\sqrt x}{\log x} - S(x).$$

Assuming the Generalized Riemann Hypothesis (GRH), S(x) also has size around
√x / log x, but it oscillates around zero. So **the race is fair if you count prime
powers**. Prime squares all help 1 mod 4, so among primes alone 3 mod 4 must make
up the difference. That is why the chart above is centred near 1 rather than 0.

The same argument applies to any modulus: classes that are *not* squares mod q
tend to lead those that are. This is a heuristic sketch, not a full proof.

## How often does 3 mod 4 lead?

Rubinstein and Sarnak (1994) showed that, assuming GRH and the linear independence
of the zeros of the relevant L-functions, the set of x where 3 mod 4 leads has
logarithmic density about **99.59%**. Here is what we measure up to 10⁸:

| Leader | Trailer | Final lead | Leader ahead (log scale) | Times trailer takes the lead |
|---|---|---:|---:|---:|
| 3 mod 4 | 1 mod 4 | 446 | 94.83% | 128 |
| 2 mod 3 | 1 mod 3 | 420 | 100.00% | 0 |
| 3 mod 8 | 1 mod 8 | 574 | 97.71% | 0 |
| 5 mod 8 | 1 mod 8 | 564 | 94.83% | 0 |
| 7 mod 8 | 1 mod 8 | 436 | 91.23% | 0 |

Two cautions:

- **Small numbers weigh heavily on a log scale.** Most of the missing 5% in the first
  row comes from the opening ties, such as before 3 has appeared. Measured from
  1,000 to 10⁸ instead, 3 mod 4 leads 99.89% of the time. Neither figure is the
  limiting density.
- **Zero upsets does not mean none exist.** 1 mod 3 first takes the lead at
  608,981,813,029 (Bays and Hudson, 1978), far beyond our range.

## Run it

Python 3.10 or newer, with nothing to install.

```
python race.py                         # 3 mod 4 against 1 mod 4, up to 10^6
python race.py 3 2 1 10000000          # 2 mod 3 against 1 mod 3, up to 10^7
python make_results.py                 # rebuild the charts and data, up to 10^8
python -m unittest discover -s tests   # run the tests
```

| File | Contents |
|---|---|
| `primes.py` | Segmented sieve of Eratosthenes |
| `race.py` | Runs a race and records lead changes |
| `make_results.py` | Produces the charts and `results/races.csv` |

## References

- M. Rubinstein and P. Sarnak, "Chebyshev's Bias", *Experimental Mathematics* 3 (1994), 173–197.
- A. Granville and G. Martin, "Prime Number Races", *American Mathematical Monthly* 113 (2006), 1–33.
- C. Bays and R. H. Hudson, "Details of the first region of integers x with π₃,₂(x) < π₃,₁(x)", *Mathematics of Computation* 32 (1978), 571–576.
