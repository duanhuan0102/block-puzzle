import json
import pathlib

levels = json.loads(pathlib.Path(r"D:\project\block-puzzle\tools\levels-real.json").read_text(encoding="utf-8"))
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def norm(cells):
    mx = min(c[0] for c in cells)
    my = min(c[1] for c in cells)
    return [[x - mx, y - my] for x, y in cells]


def split(cells, seam):
    k, ax = seam["k"], seam["axis"]
    sides = [[], []]
    for x, y in cells:
        side = 1 if ((x if ax == "v" else y) >= k) else 0
        sides[side].append([x, y])
    return sides


def phrase(cells, ox, oy):
    pts = sorted((oy + y + 1, ox + x + 1) for x, y in cells)
    return ", ".join(f"row {r}, column {c}" for r, c in pts)


def shape_blurb(cells):
    w = max(c[0] for c in cells) + 1
    h = max(c[1] for c in cells) + 1
    n = len(cells)
    art = "an" if str(n)[0] == "8" else "a"
    return f"{art} {n}-cell piece ({w} wide, {h} tall)"


def cut_words(seam, off_cells):
    k = seam["k"]
    if seam["axis"] == "v":
        where = f"a vertical cut just after column {k} of this piece (columns are counted from the piece's own left edge, starting at 1, so the cut sits between its column {k} and column {k + 1})"
    else:
        where = f"a horizontal cut just after row {k} of this piece (rows are counted from the piece's own top edge, starting at 1, so the cut sits between its row {k} and row {k + 1})"
    return where, len(off_cells)


pages = []
summaries = []

for lv in levels:
    L, n, cuts = lv["L"], lv["n"], lv["cuts"]
    board = [["."] * n for _ in range(n)]
    bins = []
    places = []
    cut_steps = []
    for i, q in enumerate(lv["pieces"]):
        letter = LETTERS[i]
        if not q["mod"]:
            if q["sol"]:
                cells = q["cells"]
                ox, oy = q["sol"]["x"], q["sol"]["y"]
                for x, y in cells:
                    board[oy + y][ox + x] = letter
                places.append(
                    {
                        "letter": letter,
                        "cells": len(cells),
                        "text": f"Place piece {letter} ({shape_blurb(cells)}) with its top-left on row {oy + 1}, column {ox + 1}. It covers {phrase(cells, ox, oy)}.",
                    }
                )
            else:
                bins.append(
                    f"Piece {letter} is {shape_blurb(q['cells'])}. Drag the whole piece into the bin. It is not part of this fill."
                )
            continue
        sides = split(q["cells"], q["mod"]["seam"])
        if q["mod"]["type"] == "extra":
            side = int(next(iter(q["mod"]["keep"])))
            sol = q["mod"]["keep"][str(side)]
            kept = norm(sides[side])
            off = sides[1 - side]
            ox, oy = sol["x"], sol["y"]
            for x, y in kept:
                board[oy + y][ox + x] = letter
            where, off_n = cut_words(q["mod"]["seam"], off)
            cut_steps.append(
                f"Piece {letter} is the one that will not fit until you cut it. It is {shape_blurb(q['cells'])}. Make {where}. Throw away the {off_n}-cell offcut. Place what remains with its top-left on row {oy + 1}, column {ox + 1}. That part covers {phrase(kept, ox, oy)}."
            )
        else:
            where, _ = cut_words(q["mod"]["seam"], [])
            bits = []
            for side in (0, 1):
                sol = q["mod"]["keep"][str(side)]
                kept = norm(sides[side])
                ox, oy = sol["x"], sol["y"]
                mark = letter if side == 0 else letter.lower()
                for x, y in kept:
                    board[oy + y][ox + x] = mark
                bits.append(
                    f"the {len(kept)}-cell half goes with its top-left on row {oy + 1}, column {ox + 1} and covers {phrase(kept, ox, oy)}"
                )
            cut_steps.append(
                f"Piece {letter} is two blocks fused into {shape_blurb(q['cells'])}. Make {where}. Keep both halves: {bits[0]}; {bits[1]}."
            )

    holes = sum(ch == "." for row in board for ch in row)
    if holes:
        raise SystemExit(f"level {L} holes {holes}")

    bin_n = sum(1 for q in lv["pieces"] if not q["mod"] and not q["sol"])
    off_n = 0
    for q in lv["pieces"]:
        if q["mod"] and q["mod"]["type"] == "extra":
            off_n += 1
    cut_word = "no scissors" if cuts == 0 else ("1 scissor cut" if cuts == 1 else f"{cuts} scissor cuts")
    one = f"{n}×{n} board, {cut_word}, bin {bin_n} whole piece{'s' if bin_n != 1 else ''}"
    if off_n:
        one += f", plus {off_n} offcut{'s' if off_n != 1 else ''} after cutting"
    summaries.append({"level": L, "n": n, "cuts": cuts, "bins": bin_n, "one": one})

    title = f"Puzzle Block Torture Level {L} Solution"
    if cuts == 0:
        desc = f"Level {L} solution: a {n}×{n} board with no scissors. Bin {bin_n} spare pieces and place the other three so all {n * n} cells are covered."
    else:
        desc = f"Level {L} solution: a {n}×{n} board with {cut_word}. Bin the spare pieces, make the cut{'s' if cuts != 1 else ''} below, and cover all {n * n} cells."

    prev = f"[← Level {L - 1}](/levels/{L - 1})" if L > 1 else "[← All levels](/levels)"
    nxt = f"[Level {L + 1} →](/levels/{L + 1})" if L < 30 else "[All levels →](/levels)"
    grid = "\n".join(" ".join(ch for ch in row) for row in board)
    place_lines = "\n".join(f"{i}. {p['text']}" for i, p in enumerate(sorted(places, key=lambda p: -p["cells"]), 1))
    bin_lines = "\n".join(f"- {b}" for b in bins) if bins else "- None. Every whole piece is used."
    cut_lines = "\n".join(f"{i}. {c}" for i, c in enumerate(cut_steps, 1)) if cut_steps else ""

    if cuts == 0:
        cut_section = "Level 1 does not give you the scissors. The button stays off, and the board is solved by placing and binning only.\n"
    else:
        cut_section = (
            f"This level gives you {cut_word}. The pieces are built so they do not cover the board until you make "
            f"{'that cut' if cuts == 1 else 'those cuts'}. Spend {'it' if cuts == 1 else 'them'} on the piece"
            f"{'' if len(cut_steps) == 1 else 's'} below, not on a random block.\n\n"
            f"## Where to cut\n\n{cut_lines}\n"
        )

    body = f"""[Play the game](/) · [All levels](/levels) · [Solution chart](/solution)

Level {L} is a **{n}×{n}** board ({n * n} cells) with **{cut_word}**. Bin {bin_n} whole piece{"s" if bin_n != 1 else ""}{" and " + str(off_n) + " offcut" + ("s" if off_n != 1 else "") + " after you cut" if off_n else ""}, then cover every cell.

Rows are counted from the top, columns from the left. Match each piece by its shape. The letters below are only labels for this page — the game does not print them on the blocks.

## Pieces to bin

{bin_lines}

{cut_section}
## Pieces to place

Place the larger pieces first. Each "top-left" is the top-left cell of that piece's own bounding box.

{place_lines}

## Filled board

```
{grid}
```

Read each letter as one placed piece. A lowercase letter is the second half of a piece you cut in two. A dot would be an empty cell — a finished board has none.

## Level {L} questions

### How many cuts does Puzzle Block Torture level {L} give me?

{"None. Level 1 is solved without the scissors." if cuts == 0 else f"{cuts}. After {'that cut' if cuts == 1 else 'those cuts'} the counter hits zero, so do not spend a cut on a piece this page tells you to bin whole."}

### What if my blocks do not look like this?

These coordinates are the orientation the level starts in. Match the piece by the cells it covers, then drag it. You do not rotate the block. If the pile looks like a different set, open the pause menu and replay this level number.

{prev} · [All levels](/levels) · {nxt}
"""
    faq = [
        {
            "q": f"How many cuts does Puzzle Block Torture level {L} give me?",
            "a": "None. Level 1 is solved without the scissors."
            if cuts == 0
            else f"{cuts}. Use {'it' if cuts == 1 else 'them'} on the piece this page names, then cover the rest of the {n}×{n} board.",
        },
        {
            "q": f"Which pieces do I throw away on level {L}?",
            "a": f"Bin {bin_n} whole piece{'s' if bin_n != 1 else ''}."
            + (f" Also bin {off_n} offcut{'s' if off_n != 1 else ''} after the cut." if off_n else " This route does not leave an offcut.")
            + " The other pieces stay on the board.",
        },
    ]
    pages.append(
        {
            "path": f"/levels/{L}",
            "title": title,
            "description": desc[:180],
            "body": body,
            "content": {"faq": faq},
        }
    )

path = pathlib.Path(r"D:\project\block-puzzle\tools\level-pages.json")
path.write_text(json.dumps({"pages": pages, "summaries": summaries}, ensure_ascii=False), encoding="utf-8")
print("pages", len(pages), "bytes", path.stat().st_size)
print("desc lens", min(len(p["description"]) for p in pages), max(len(p["description"]) for p in pages))
print("body lens", min(len(p["body"]) for p in pages), max(len(p["body"]) for p in pages))
