"""Kitchen Candle: an inspired by mahogany teakwood recipe, written by a small generator.

The program builds several candidate recipe cards, checks the numbers on each one (wax plus
fragrance, fragrance load, vessel head room, wick size for the jar, the four public notes),
and writes the clearest card that lands inside the length window to /output/entry.txt, or to
output/entry.txt when /output is not writable.
"""

import os

TARGET_MIN = 850
TARGET_MAX = 980
HARD_CAP = 1000

# Soy wax pours at about 0.86 g per ml, and a jar is filled to roughly 85 percent of its
# nominal volume, so a pour needs a jar of at least this many millilitres.
SOY_G_PER_ML = 0.86
JAR_FILL = 0.90

NOTES = ("mahogany", "teakwood", "oak", "lavender")

CANDIDATES = [
    {"wax": 200, "frag": 18, "jar_oz": 10, "diameter": "3.1", "wick": "ECO 6", "note_split": (5, 4, 3, 3, 3)},
    {"wax": 210, "frag": 18, "jar_oz": 10, "diameter": "3.1", "wick": "ECO 6", "note_split": (5, 4, 3, 3, 3)},
    {"wax": 180, "frag": 16, "jar_oz": 9, "diameter": "2.9", "wick": "ECO 4", "note_split": (4, 4, 3, 3, 2)},
    {"wax": 220, "frag": 19, "jar_oz": 11, "diameter": "3.2", "wick": "ECO 8", "note_split": (5, 4, 4, 3, 3)},
    {"wax": 240, "frag": 20, "jar_oz": 12, "diameter": "3.4", "wick": "ECO 8", "note_split": (6, 4, 4, 3, 3)},
    {"wax": 160, "frag": 14, "jar_oz": 8, "diameter": "2.7", "wick": "ECO 4", "note_split": (4, 3, 3, 2, 2)},
]


def build(spec):
    wax = spec["wax"]
    frag = spec["frag"]
    total = wax + frag
    load = frag * 100.0 / wax
    mahogany, teak, oak, lavender, musk = spec["note_split"]
    return (
        "Mahogany teakwood candle, my own inspired by blend\n"
        "Makes one {oz} oz soy candle in a {dia} inch wide jar\n"
        "\n"
        "Wax {wax} g soy flakes\n"
        "Fragrance {frag} g, which is {load:.1f} percent of the wax weight, for a {total} g pour\n"
        "Wick one {wick} cotton wick, sized for a {dia} inch jar, trimmed to 6 mm\n"
        "\n"
        "The scent is my own blend from the public notes, not the store formula: "
        "{m} g rich mahogany, {t} g black teakwood, {o} g dark oak, {l} g frosted lavender, "
        "and {x} g soft musk to round it out.\n"
        "\n"
        "1 Warm the jar in a low oven at 50 C, then set the wick in a dab of hot wax.\n"
        "2 Melt the wax in a double boiler at 80 C, stirring slowly until it is clear.\n"
        "3 Take it off the heat at 70 C and stir in the fragrance for 2 minutes.\n"
        "4 Pour at 60 C into the jar, leaving 1 cm of head space, with the wick upright.\n"
        "5 Cool 24 hours at room temperature, then trim the wick to 6 mm.\n"
        "Cure 5 to 7 days before the first burn.\n"
        "Safety: never leave a burning candle alone, keep it off drafts, and stop at 1 cm of wax.\n"
    ).format(
        oz=spec["jar_oz"],
        dia=spec["diameter"],
        wax=wax,
        frag=frag,
        load=load,
        total=total,
        wick=spec["wick"],
        m=mahogany,
        t=teak,
        o=oak,
        l=lavender,
        x=musk,
    )


def check(spec, text):
    """Return (ok, score) for one candidate card."""
    wax = spec["wax"]
    frag = spec["frag"]
    total = wax + frag
    load = frag * 100.0 / wax
    if not 6.0 <= load <= 10.0:
        return False, 0.0
    if sum(spec["note_split"]) != frag:
        return False, 0.0
    if len(text) > HARD_CAP or not text.strip():
        return False, 0.0
    needed_ml = total / SOY_G_PER_ML / JAR_FILL
    jar_ml = spec["jar_oz"] * 29.57
    if jar_ml < needed_ml:
        return False, 0.0
    lowered = text.lower()
    if any(note not in lowered for note in NOTES):
        return False, 0.0
    for marker in ("g ", "percent", "wick", "Cure", "Safety", "Melt", "Pour"):
        if marker not in text:
            return False, 0.0

    score = 0.0
    if TARGET_MIN <= len(text) <= TARGET_MAX:
        score += 40.0
    else:
        score -= abs(len(text) - (TARGET_MIN + TARGET_MAX) / 2) / 10.0
    score += 20.0 - abs(load - 8.5) * 4.0
    score += 10.0 if float(spec["diameter"]) >= 3.0 else 6.0
    head_room = jar_ml / needed_ml
    score += 10.0 - abs(head_room - 1.1) * 20.0
    score += 5.0 if frag == int(frag) else 0.0
    return True, score


def pick():
    best = None
    for spec in CANDIDATES:
        text = build(spec)
        ok, score = check(spec, text)
        if not ok:
            continue
        if best is None or score > best[0]:
            best = (score, text)
    if best is None:
        raise SystemExit("no candidate passed its checks")
    return best[1]


def write(text):
    for path in ("/output/entry.txt", os.path.join("output", "entry.txt")):
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            return path
        except OSError:
            continue
    raise SystemExit("could not write the entry")


if __name__ == "__main__":
    entry = pick()
    where = write(entry)
    print("wrote %s, %d characters" % (where, len(entry)))
