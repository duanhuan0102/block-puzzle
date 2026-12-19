import json
import pathlib

d = json.loads(pathlib.Path(r"D:\project\block-puzzle\tools\level-pages.json").read_text(encoding="utf-8"))
rows = []
cards = []
for s in d["summaries"]:
    L = s["level"]
    rows.append(f"| [{L}](/levels/{L}) | {s['n']}×{s['n']} | {s['cuts']} | {s['bins']} | {s['one']} |")
    cards.append(f"[Level {L}](/levels/{L})")

table = "\n".join(
    [
        "| Level | Board | Cuts | Whole pieces to bin | What to do |",
        "| --- | --- | --- | --- | --- |",
        *rows,
    ]
)
index = f"""Every level below is the board the game actually deals for that number: the size, the scissors budget, which pieces to throw in the bin, and where the rest sit. Open a level for the cell-by-cell steps.

## All 30 levels

{table}

## How the levels get harder

Levels 1–6 are 4×4. Levels 7–12 open the 5×5 boards, 13–15 are 6×6, and 16–18 are 7×7. After that the size jumps around: a later level can drop back to 4×4 (level 25) or stay on 7×7 (level 30). The scissors budget follows the board, not the level number. Level 1 has no cut. Most smaller boards give one cut. The 6×6 and 7×7 boards give two.

## What is a level actually asking?

- **Fill the board.** Every cell has to be covered.
- **Only the cells count.** You do not have to use every block.
- **Cuts are a budget.** The counter under the scissors shows how many you have on this board.
- **The bin is a tool.** The pages above name the pieces that belong in it.

## Stuck on a board? Try this order

1. **Undo the last move.** One cell in the wrong spot blocks the rest.
2. **Bin the piece this guide names,** instead of restarting blind.
3. **Spend a cut only on the piece the level page points at.**
4. **Use the hint button** if the coordinates still will not click.

The full walkthrough of the buttons is on [how to play](/how-to-play) and [controls](/controls). A board that reads 16/16 and still will not clear is covered on [stuck at 16/16](/stuck-at-16-16).

[Play Puzzle Block Torture](/) · [Solution chart](/solution)
"""
pathlib.Path(r"D:\project\block-puzzle\tools\levels-index.md").write_text(index, encoding="utf-8")
print(len(index))
