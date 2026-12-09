"""Regenerate everything in results/ (a few seconds at the default 10^8)."""

import csv
import sys
from math import exp, log, sqrt
from pathlib import Path

from race import run_race

OUT = Path(__file__).resolve().parent / "results"
RACES = [(4, 3, 1), (3, 2, 1), (8, 3, 1), (8, 5, 1), (8, 7, 1)]
W, H, L, R, T, B = 800, 380, 60, 24, 74, 52

STYLE = """<style>
svg{--bg:#ffffff;--ink:#191919;--muted:#666666;--grid:#e6e6e6;--zero:#999999;--s1:#257de0}
@media (prefers-color-scheme:dark){svg{--bg:#191919;--ink:#efefef;--muted:#9c9c9c;--grid:#333333;--zero:#777777;--s1:#338ced}}
.bg{fill:var(--bg)}text{font:13px system-ui,sans-serif;fill:var(--muted)}
.title{font-size:17px;font-weight:600;fill:var(--ink)}.note{fill:var(--ink)}
.grid{stroke:var(--grid)}.zero{stroke:var(--zero)}
.line{fill:none;stroke:var(--s1);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
</style>"""


def chart(path, title, subtitle, points, xticks, yticks, xlabel, xmap=float, note=None):
    x0, x1 = xmap(points[0][0]), xmap(points[-1][0])
    y0, y1 = yticks[0], yticks[-1]
    X = lambda v: L + (xmap(v) - x0) / (x1 - x0) * (W - L - R)
    Y = lambda v: H - B - (v - y0) / (y1 - y0) * (H - T - B)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}">',
         STYLE, f'<rect class="bg" width="{W}" height="{H}" rx="8"/>',
         f'<text class="title" x="20" y="30">{title}</text>',
         f'<text x="20" y="52">{subtitle}</text>']
    for v in yticks:
        s.append(f'<line class="{"zero" if v == 0 else "grid"}" x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        s.append(f'<text x="{L-10}" y="{Y(v)+4:.1f}" text-anchor="end">{v:g}</text>')
    for v, label in xticks:
        s.append(f'<text x="{X(v):.1f}" y="{H-B+20}" text-anchor="middle">{label}</text>')
    s.append(f'<text x="{(L+W-R)/2}" y="{H-10}" text-anchor="middle">{xlabel}</text>')
    d = "M" + "L".join(f"{X(x):.1f} {Y(y):.2f}" for x, y in points)
    s.append(f'<path class="line" d="{d}"/>')
    if note:
        x, y, label = note
        s.append(f'<text class="note" x="{X(x):.1f}" y="{Y(y):.1f}" text-anchor="middle">{label}</text>')
    path.write_text("\n".join(s) + "\n</svg>\n", encoding="utf-8", newline="\n")


def main(limit):
    OUT.mkdir(exist_ok=True)

    # Headline race, sampled evenly in log(x) from 10^3.
    n = 900
    grid = [exp(log(1000) + i / n * log(limit / 1000)) for i in range(n + 1)]
    grid[-1] = limit
    samples, state = [], {"i": 0, "lead": 0}

    def sample(p, lead):
        while state["i"] <= n and grid[state["i"]] < p:
            x = grid[state["i"]]
            samples.append((x, state["lead"] * log(x) / sqrt(x)))
            state["i"] += 1
        state["lead"] = lead

    rows = []
    for q, a, b in RACES:
        r = run_race(q, a, b, limit, on_prime=sample if (q, a, b) == RACES[0] else None)
        rows.append([q, a, b, limit, r.count_a, r.count_b, r.lead, f"{r.log_share_a:.4f}",
                     len(r.b_takes_lead), r.b_takes_lead[0] if r.b_takes_lead else ""])
    sample(float("inf"), 0)
    with open(OUT / "races.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("q a b limit count_a count_b lead log_share_a b_takes_lead first_b_lead".split())
        w.writerows(rows)

    powers = range(3, len(str(limit)))
    chart(OUT / "normalized.svg", "The 3 mod 4 team usually leads, and theory predicts by how much",
          "Lead of 3 mod 4 over 1 mod 4, times log(x)/√x. Theory predicts a long-run average of 1.",
          samples, [(10**k, f"10{'⁰¹²³⁴⁵⁶⁷⁸⁹'[k]}") for k in powers if k < 10],
          [-1, 0, 1, 2, 3], "x (log scale)", log)

    steps, prev = [], 0

    def zoom(p, lead):
        nonlocal prev
        if 26000 <= p <= 27600:
            steps.extend([(p, prev), (p, lead)])
        prev = lead

    run_race(4, 3, 1, 27600, on_prime=zoom)
    chart(OUT / "first_upset.svg", "The first upset lasts two whole numbers",
          "Lead of 3 mod 4 over 1 mod 4. It drops to −1 at 26,861 and returns to 0 at 26,863.",
          steps, [(v, f"{v:,}") for v in (26200, 26600, 27000, 27400)],
          [-5, 0, 5, 10, 15], "x", note=(26861, -3.6, "26,861"))
    print("min/max normalized:", min(y for _, y in samples), max(y for _, y in samples),
          "mean:", sum(y for _, y in samples) / len(samples),
          "zoom:", min(y for _, y in steps), max(y for _, y in steps))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10**8)
