#!/usr/bin/env python3
"""Draws the graphics of the profile README. Run it after a change: python3 assets/generate.py"""

from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", edge="#30363d", ink="#f0f6fc", soft="#9198a1", green="#3fb950", cyan="#39c5cf",
                 blue="#58a6ff", violet="#bc8cff", amber="#e3b341", orange="#ff9e64", red="#ff7b72"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", edge="#d0d7de", ink="#1f2328", soft="#59636e", green="#1a7f37", cyan="#1b7c83",
                  blue="#0969da", violet="#8250df", amber="#9a6700", orange="#bc4c00", red="#cf222e"),
}

# Everything is visible without animation; the animations only delay when it appears.
STYLE = """
.in{animation:in .35s ease-out backwards}
.cover{transform:scaleX(0);transform-box:fill-box;transform-origin:100% 50%;animation-name:type;animation-fill-mode:backwards}
.px{animation:px .4s ease-out backwards}
.cursor{animation:blink 1.1s steps(1) infinite}
@keyframes in{from{opacity:0}}
@keyframes type{from{transform:scaleX(1)}to{transform:scaleX(0)}}
@keyframes px{from{opacity:0}}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def save(name, theme, width, height, title, body):
    (HERE / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">\n'
        f"<title>{escape(title)}</title>\n<style>{STYLE}</style>\n{body}\n</svg>\n", encoding="utf-8")


def text(x, y, words, size, fill, weight=400, font=MONO, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(words)}</text>')


def panel(c, width, height, radius=12):
    return f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="{radius}" fill="{c["bg"]}" stroke="{c["edge"]}" stroke-width="1.5"/>'


def shown(body, at):
    return f'<g class="in" style="animation-delay:{at}s">{body}</g>'


def typed(c, y, command, at, seconds):
    """A prompt whose command is uncovered one step at a time."""
    prompt = shown(text(36, y, "$", 18, c["green"], 700), max(at - .3, 0))
    cover = (f'<rect class="cover" x="56" y="{y - 20}" width="{len(command) * 11.6:.0f}" height="28" fill="{c["bg"]}" '
             f'style="animation-duration:{seconds}s;animation-delay:{at}s;animation-timing-function:steps({len(command)})"/>')
    return prompt + text(58, y, command, 18, c["ink"]) + cover


MONOGRAM = ["####..#...#", "#...#.#...#", "#...#.#...#", "#...#.#...#", "#...#.#...#", "#...#..#.#.", "####....#.."]


def terminal(theme, c):
    w, h = 840, 424
    body = f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{c["green"]}"/><stop offset=".5" stop-color="{c["cyan"]}"/><stop offset="1" stop-color="{c["blue"]}"/></linearGradient></defs>'
    body += panel(c, w, h)
    body += f'<path d="M1.5 40V12.75a11.25 11.25 0 0 1 11.25-11.25H{w - 12.75}a11.25 11.25 0 0 1 11.25 11.25V40Z" fill="{c["bar"]}"/><path d="M1.5 40H{w - 1.5}" stroke="{c["edge"]}"/>'
    for x, colour in ((24, "#ff5f57"), (44, "#febc2e"), (64, "#28c840")):
        body += f'<circle cx="{x}" cy="20.5" r="6" fill="{colour}"/>'
    body += text(w / 2, 26, "daniel@github: ~", 14, c["soft"], anchor="middle")

    body += typed(c, 82, "whoami", .4, .5)
    body += shown(text(34, 138, "Daniel Vu", 50, "url(#g)", 800, SANS, extra='letter-spacing="-1.5"'), 1.1)
    body += shown(text(36, 172, "Full-stack Software Engineer / Technical Architect", 17, c["ink"], 600), 1.3)

    cell, left, top = 14, 646, 68
    colours = [c["green"], c["cyan"], c["blue"]]
    for row, line in enumerate(MONOGRAM):
        for col, mark in enumerate(line):
            if mark == "#":
                body += (f'<rect class="px" style="animation-delay:{1.1 + (row + col) * .05:.2f}s" x="{left + col * cell}" y="{top + row * cell}" '
                         f'width="{cell - 2}" height="{cell - 2}" rx="2" fill="{colours[min(col // 4, 2)]}"/>')

    body += typed(c, 222, "cat about.yml", 2.0, .8)
    areas = [("web", c["blue"]), ("app", c["violet"]), ("cloud", c["amber"]), ("security", c["red"])]
    chips, x = text(36, 262, "focus:", 17, c["cyan"]), 156
    for name, colour in areas:
        width = len(name) * 10 + 26
        chips += f'<rect x="{x}" y="243" width="{width}" height="28" rx="14" fill="{colour}" fill-opacity=".14" stroke="{colour}" stroke-opacity=".55"/>'
        chips += text(x + width / 2, 262, name, 16, colour, 600, anchor="middle")
        x += width + 10
    body += shown(chips, 3.0)
    rows = [("since:", "2019"), ("building:", "self-hosted and AI-powered tools"), ("motto:", "design the system, then build it end to end")]
    for i, (key, value) in enumerate(rows):
        y = 298 + i * 30
        body += shown(text(36, y, key, 17, c["cyan"]) + text(156, y, value, 17, c["ink"]), 3.2 + i * .2)
    body += shown(text(36, 396, "$", 18, c["green"], 700) + f'<rect class="cursor" x="58" y="381" width="10" height="19" fill="{c["ink"]}"/>', 3.9)
    save("terminal", theme, w, h, "Daniel Vu, Full-stack Software Engineer / Technical Architect. Focus: web, app, cloud, security.", body)


def product(theme, c, name, title, lines, language, dot, accent, public=True):
    w, h = 270, 168
    body = panel(c, w, h, 10) + f'<rect x="20" y="22" width="4" height="20" rx="2" fill="{accent}"/>'
    body += text(34, 38, title, 17, c["ink"], 700, SANS)
    for i, line in enumerate(lines):
        body += text(20, 70 + i * 21, line, 14, c["soft"], font=SANS)
    body += f'<circle cx="26" cy="144" r="5.5" fill="{dot}"/>' + text(38, 149, language, 13, c["soft"], font=SANS)
    body += text(250, 149, "open →", 13, accent, 600, anchor="end") if public else text(250, 149, "private", 13, c["soft"], anchor="end")
    save(f"product-{name}", theme, w, h, f"{title}: {' '.join(lines)}", body)


def cert(theme, c, name, mark, title, line, accent):
    w, h = 270, 76
    body = panel(c, w, h, 10)
    body += f'<path d="M38 14 58.8 26V50L38 62 17.2 50V26Z" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-width="1.75" stroke-linejoin="round"/>'
    body += text(38, 42.5, mark, 12.5, accent, 700, anchor="middle")
    body += text(70, 34, title, 13.5, c["ink"], 650, SANS) + text(70, 54, line, 12.5, c["soft"], font=SANS)
    save(f"cert-{name}", theme, w, h, f"{title}, {line}", body)


def button(theme, c, name, label, accent):
    w, h = 128, 36
    body = panel(c, w, h, 8) + text(w / 2, 23, label, 14, accent, 600, anchor="middle")
    save(f"link-{name}", theme, w, h, label, body)


def main():
    for theme, c in THEMES.items():
        terminal(theme, c)
        product(theme, c, "vibe-flow", "vibe-flow", ["From idea to reviewed pull", "request, with you approving", "every step."], "JavaScript", "#f1e05a", c["violet"])
        product(theme, c, "server-control-panel", "Server Control Panel", ["Run your Docker Compose", "server from the browser,", "not SSH."], "Go", "#00add8", c["cyan"])
        product(theme, c, "folio", "Folio", ["A writing-first wiki you host", "yourself, with instant", "full-text search."], "TypeScript", "#3178c6", c["blue"])
        product(theme, c, "ops-copilot", "ops-copilot", ["Watches alerts and CVEs,", "investigates with Claude and", "suggests a fix."], "Go", "#00add8", c["red"], public=False)
        product(theme, c, "reels", "Reels", ["Turns an idea into a narrated", "vertical video, approved over", "Telegram."], "Python", "#3572a5", c["orange"], public=False)
        product(theme, c, "my-super-app", "my-super-app", ["One launchpad for all my apps,", "with the news from their", "AI agents."], "In design", c["soft"], c["green"], public=False)
        cert(theme, c, "github", "GH", "Agentic AI Developer", "GitHub Certified", c["violet"])
        cert(theme, c, "ceh", "CEH", "Certified Ethical Hacker", "EC-Council", c["red"])
        cert(theme, c, "gcp", "GCP", "Professional Data Engineer", "Google Cloud", c["blue"])
        cert(theme, c, "aws", "AWS", "AWS Solutions Architect", "Associate", c["amber"])
        cert(theme, c, "adobe-architect", "ACM", "Adobe Commerce Architect", "Certified Master", c["orange"])
        cert(theme, c, "adobe-developer", "ACE", "Adobe Commerce Developer", "Certified Expert", c["orange"])
        button(theme, c, "website", "website", c["green"])
        button(theme, c, "linkedin", "linkedin", c["blue"])
        button(theme, c, "email", "email", c["amber"])
        button(theme, c, "credly", "credly", c["orange"])


if __name__ == "__main__":
    main()
