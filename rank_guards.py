"""Rank US guard groups for investigation. Run from conker with
python -B ../tools/rank_guards.py > build/guard-ranking.csv

A permutation preserves the multiset of guarded words with relocation metadata.
It suggests scheduling work, but proves neither independence nor C equivalence.
Within a class prefer smaller changed spans and shorter routines.
"""
import csv
import sys
from collections import Counter, defaultdict

from pad_generated_object import parse_optional_bool, parse_optional_word, parse_relocation_spec


def signature(row, side):
    return int(row[side], 0), repr(parse_relocation_spec(row[side + "_relocations"]))


def reversed_comparison(before, after):
    """BEQ/BNE and their likely forms compare rs and rt symmetrically."""
    word, relocations = before
    if word >> 26 not in (4, 5, 20, 21):
        return False
    rs, rt = (word >> 21) & 31, (word >> 16) & 31
    swapped = (word & 0xFC00FFFF) | (rt << 21) | (rs << 16)
    return rs != rt and after == (swapped, relocations)


def classify(rows):
    changes = []
    structural = False
    for row in rows:
        resize = (parse_optional_bool(row["omit"])
                  or parse_optional_word(row["insert_after"]) is not None)
        structural |= bool(resize)
        old, new = (signature(row, side) for side in ("expected", "replacement"))
        if resize or old != new:
            changes.append((int(row["offset"], 0), old, new))
    if not changes:
        return "check-only", 0, 0
    offsets, before, after = zip(*changes)
    if structural:
        kind = "length edits"
    elif Counter(before) == Counter(after):
        kind = "permutation"
    elif all(a[0] == b[0] for a, b in zip(before, after)):
        kind = "relocation only"
    elif all(reversed_comparison(a, b) for a, b in zip(before, after)):
        kind = "reversed comparison"
    elif all(a[1] == b[1] and a[0] >> 26 == b[0] >> 26
             and (a[0] & (0x7ff if a[0] >> 26 == 0 else 0xffff))
             == (b[0] & (0x7ff if b[0] >> 26 == 0 else 0xffff))
             and a[0] >> 26 not in (1, 2, 3, 16, 17, 18, 19)
             for a, b in zip(before, after)):
        kind = "register fields"
    else:
        kind = "mixed"
    return kind, len(changes), (max(offsets) - min(offsets)) // 4 + 1


def main():
    with open("progress.csv", newline="") as stream:
        owners = {(r["filename"], r["function"]): r for r in csv.DictReader(stream)
                  if r["version"] == "us" and r["language"] == "c"}
    groups = defaultdict(list)
    with open("retail_word_patches.us.csv", newline="") as stream:
        for row in csv.DictReader(stream):
            groups[row["filename"], row["function"]].append(row)
    priority = ["permutation", "reversed comparison", "register fields", "relocation only", "mixed",
                "length edits", "check-only"]
    ranked = []
    for key, rows in groups.items():
        owner = owners[key]
        kind, edits, span = classify(rows)
        ranked.append((priority.index(kind), edits, span, int(owner["length"], 0),
                       owner["section"], *key, len(rows)))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("rank,class,edits,span_words,bytes,section,filename,function,rows".split(","))
    for rank, (index, *fields) in enumerate(sorted(ranked), 1):
        writer.writerow([rank, priority[index], *fields])


if __name__ == "__main__":
    main()
