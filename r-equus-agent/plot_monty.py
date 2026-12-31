"""Plot the comparisons retained on the same 64 runs per host."""
import csv
from compare_monty import PATH, blocks


def draw():
    with PATH.open(newline="") as f:
        rows = list(csv.DictReader(f))
    ink, muted, teal, rust, grey = "#173746", "#49616a", "#006784", "#ac481e", "#d6dfdf"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 560" '
           'role="img" aria-labelledby="title desc">',
           '<title id="title">Which runs kept a second hand?</title>',
           '<desc id="desc">The informed host favours retaining the first mark. With the '
           'random host only the raw angular forecasts sometimes retain a split.</desc>',
           '<rect width="1120" height="560" fill="#fcfbf7"/>',
           f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">']

    def text(x, y, label, size=19, weight=400, color=ink, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{label}</text>')

    def symbol(x, y, name):
        if name == "first_mark":
            svg.append(f'<rect x="{x-5}" y="{y-9}" width="10" height="18" fill="{teal}"/>')
        elif name.endswith("position"):
            svg.append(f'<path d="M{x},{y-10} l6,10 -6,10 -6,-10Z" fill="{rust}"/>')
        else:
            assert name == "pool"  # The open door can never match a candidate.
            svg.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{grey}"/>')

    text(32, 45, "Which runs kept a second hand?", 32, 700)
    text(32, 80, "Within each host, read down a column to compare three ways of scoring the same plays.", 21)
    for x, name, caption in [(39, "first_mark", "First mark"), (214, "first_position", "Position"),
                             (371, "pool", "Kept one hand")]:
        symbol(x, 118, name)
        text(x+17, 125, caption, 19, 600)
    text(1085, 125, "Any split", 18, 600, muted, "end")
    for host, heading, y in [("informed", "Host always reveals a goat", 170),
                             ("random", "Host opens at random, only goat reveals retained", 357)]:
        text(32, y, heading, 23, 700)
        for i, (label, name) in enumerate([("frequency", "Frequency"), ("raw", "Raw R-rule"),
                                           ("corrected", "Rescaled R-rule")]):
            chosen = blocks(rows, host, label)["selected"]
            cy = y + 37 + i*41
            text(32, cy+6, name)
            for j, row in enumerate(chosen):
                symbol(197+13*j, cy, row["question"])
            count = sum(r["question"] != "pool" for r in chosen)
            text(1085, cy+6, f"{count}/64", 19, 700, ink, "end")
    text(32, 535, "Norm keeps the best comparison only when it reduces mean squared error by more than 0.02.",
         18, 400, muted)
    return "\n".join([*svg, "</g></svg>"])


if __name__ == "__main__":
    print(draw())
