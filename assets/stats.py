#!/usr/bin/env python3
"""Draws the panel with the activity of the last year, from what collect.py counted: python3 assets/stats.py stats.json"""

import json
import sys
from datetime import date
from statistics import quantiles

from generate import SANS, THEMES, panel, save, text


def streak(counts):
    best = run = 0
    for count in counts:
        run = run + 1 if count else 0
        best = max(best, run)
    return best


def levels(counts):
    """The shade of each day, 0 to 4, like GitHub: equal steps up to the busiest day that is not an outlier."""
    active = [c for c in counts if c]
    if len(active) < 2:
        return [4 if c else 0 for c in counts]
    low, _, high = quantiles(active, n=4)
    top = max(c for c in active if c <= high + 1.5 * (high - low))
    return [min(4, -(-4 * c // top)) for c in counts]


def activity(theme, c, stats):
    w, h, left, grid, pitch, cell = 840, 290, 36, 68, 13.9, 11
    days = stats["days"]
    counts = [d["count"] for d in days]
    body = f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{c["green"]}"/><stop offset="1" stop-color="{c["cyan"]}"/></linearGradient></defs>'
    body += panel(c, w, h)
    body += text(left, 60, f'{stats["total"]:,}', 40, "url(#g)", 800, SANS, extra='letter-spacing="-1"')
    body += text(left, 84, "contributions in the last year", 14, c["soft"], font=SANS)
    numbers = [("commits", stats["commits"]), ("pull requests", stats["pull requests"]), ("issues", stats["issues"]),
               ("active days", sum(1 for n in counts if n)), ("longest streak", streak(counts))]
    for i, (label, value) in enumerate(numbers):
        x = 318 + i * 102
        body += text(x, 58, f"{value:,}", 21, c["ink"], 700) + text(x, 84, label, 13, c["soft"], font=SANS)
    first = date.fromisoformat(days[0]["date"])
    offset = first.isoweekday() % 7
    shades = [(c["soft"], .16)] + [(c["green"], opacity) for opacity in (.3, .5, .75, 1)]
    square = lambda x, y, level: (f'<rect x="{x:g}" y="{y:g}" width="{cell}" height="{cell}" rx="2.5" '
                                  f'fill="{shades[level][0]}" fill-opacity="{shades[level][1]}"/>')
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body += text(left, f"{138 + row * pitch + 9.5:g}", name, 12, c["soft"], font=SANS)
    month, last_x = None, -99
    for i, (day, level) in enumerate(zip(days, levels(counts))):
        week, row = divmod(i + offset, 7)
        x, y = grid + week * pitch, 138 + row * pitch
        body += square(x, y, level)
        d = date.fromisoformat(day["date"])
        if d.month != month and d.day <= 7:
            month = d.month
            if x - last_x > 36:
                body += text(x, 128, d.strftime("%b"), 12, c["soft"], font=SANS)
                last_x = x
    body += text(left, 268, f'updated {days[-1]["date"]}', 12, c["soft"])
    body += text(694, 268, "Less", 12, c["soft"], font=SANS, anchor="end") + text(774, 268, "More", 12, c["soft"], font=SANS)
    body += "".join(square(701 + level * pitch, 258.5, level) for level in range(5))
    save("activity", theme, w, h, f'{stats["total"]:,} contributions in the last year: ' + ", ".join(f"{v:,} {k}" for k, v in numbers), body)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        data = json.load(file)
    for name, colours in THEMES.items():
        activity(name, colours, data)
