"""Rank US guard groups for investigation. Run from conker with
python -B ../tools/rank_guards.py > build/guard-ranking.csv

Use --stack to list changed stack displacements, including cross-register
loads and stores. The report ranks by fewest other edits and excludes
length edits. Matching offsets alone do not prove a shared lifetime.
Use --families to group complete guard patterns that differ only by a
constant offset. Each member still needs independent source and image checks.
Use --shifts for fixed-size groups ranked by fewest unexplained edits,
then longest run. Positive shifts move toward higher fitted offsets.
A permutation preserves the multiset of guarded words with relocation metadata.
It suggests scheduling work, but proves neither independence nor C equivalence.
Stack and address pairs describe instruction fields only. Check live ranges,
loads, aliasing and relocation binding before changing any source.
Within a class prefer smaller changed spans and shorter routines.
"""
import argparse
import csv
import sys
from collections import Counter, defaultdict

from pad_generated_object import parse_optional_bool, parse_optional_word, parse_relocation_spec


def signature(row, side):
    refs = parse_relocation_spec(row[side + "_relocations"])
    return int(row[side], 0), None if refs is None else tuple(refs)


def reversed_comparison(before, after):
    """BEQ/BNE and their likely forms compare rs and rt symmetrically."""
    word, relocations = before
    if word >> 26 not in (4, 5, 20, 21):
        return False
    rs, rt = (word >> 21) & 31, (word >> 16) & 31
    swapped = (word & 0xFC00FFFF) | (rt << 21) | (rs << 16)
    return rs != rt and after == (swapped, relocations)


def swapped_float_operands(before, after):
    """Recognize reversed inputs to ADD, MUL and ordered equality in COP1."""
    word, refs = before
    if word >> 21 not in (0x230, 0x231) or word & 63 not in (0, 2, 0x32):
        return False
    delta = ((word >> 16) ^ (word >> 11)) & 31
    swapped = word ^ (delta << 16) ^ (delta << 11)
    return delta != 0 and after == (swapped, refs)


def signed_offset(word):
    return ((word & 0xffff) ^ 0x8000) - 0x8000


def offset_pair(changes):
    """Two changed sites can suggest a moved spill or a shifted base."""
    if len(changes) != 2:
        return None
    start, end = sorted(changes, key=lambda item: item[0])
    if start[0] == end[0]:
        return None
    first, refs = start[1]
    last, tail_refs = end[1]
    if any(a >> 16 != b >> 16 or r != t for _, (a, r), (b, t) in changes):
        return None
    load = {40: 32, 41: 33, 43: 35, 57: 49, 61: 53, 63: 55}
    base = (first >> 21) & 31
    target = (first >> 16) & 31
    last_base = (last >> 21) & 31
    last_target = (last >> 16) & 31
    if (refs == tail_refs == () and load.get(first >> 26) == last >> 26
            and base == last_base == 29 and target == last_target
            and all((changes[0][side][0] & 0xffff) == (changes[1][side][0] & 0xffff)
                    for side in (1, 2))):
        return "stack spill pair"
    if (first >> 26 == 9 and refs and len(refs) == 1 and refs[0][0] == "R_MIPS_LO16"
            and tail_refs == () and last >> 26 in set(load) | set(load.values()) | {36, 37}
            and target == last_base != 0
            and sum(signed_offset(a) - signed_offset(b) for _, (a, _), (b, _) in changes) == 0):
        return "base displacement pair"
    return None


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
    pair = offset_pair(changes)
    if structural:
        kind = "length edits"
    elif Counter(before) == Counter(after):
        kind = "permutation"
    elif all(a[0] == b[0] for a, b in zip(before, after)):
        kind = "relocation only"
    elif all(reversed_comparison(a, b) for a, b in zip(before, after)):
        kind = "reversed comparison"
    elif all(swapped_float_operands(a, b) for a, b in zip(before, after)):
        kind = "FP operand swap"
    elif pair:
        kind = pair
    elif all(a[1] == b[1] and a[0] >> 26 == b[0] >> 26
             and (a[0] & (0x7ff if a[0] >> 26 == 0 else 0xffff))
             == (b[0] & (0x7ff if b[0] >> 26 == 0 else 0xffff))
             and a[0] >> 26 not in (1, 2, 3, 16, 17, 18, 19)
             for a, b in zip(before, after)):
        kind = "register fields"
    else:
        kind = "mixed"
    return kind, len(changes), (max(offsets) - min(offsets)) // 4 + 1


def shifted_run(rows):
    """Find the longest contiguous move among explicitly changed, fixed-size sites.

    Return (run length, total hits at this displacement, signed word shift,
    first raw byte offset). Missing relocation evidence breaks a run. A resize
    changes the offset basis, so it needs a separate raw/fitted alignment.
    """
    sites = {}
    for row in rows:
        if parse_optional_bool(row["omit"]) or parse_optional_word(row["insert_after"]) is not None:
            return None
        old, new = (signature(row, side) for side in ("expected", "replacement"))
        if old != new and old[1] is not None and new[1] is not None:
            sites[int(row["offset"], 0)] = old, new

    best = None
    for words in range(-8, 9):
        if not words:
            continue
        delta = words * 4
        hits = sorted(i for i, (old, _) in sites.items()
                      if i + delta in sites and old == sites[i + delta][1])
        start = None
        for n, offset in enumerate(hits):
            if n == 0 or offset != hits[n - 1] + 4:
                start = offset
            length = (offset - start) // 4 + 1
            if length >= 3:
                score = (length, len(hits), -abs(words), -start, words)
                if best is None or score > best:
                    best = score
    if best:
        length, total, _, start, words = best
        return length, total, words, -start
    return None


def report_shifts(groups, owners):
    ranked = []
    for key, rows in groups.items():
        run = shifted_run(rows)
        if run is None:
            continue
        length, total, shift, start = run
        kind, edits, _ = classify(rows)
        owner = owners[key]
        priority = (edits - total, -length, abs(shift), key)
        ranked.append((priority, [owner["section"], *key, kind, edits, total,
                                  length, shift, hex(start), hex(start + 4 * shift)]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["rank", "section", "filename", "function", "class", "edits",
                     "shifted_sites", "run_words", "shift_words", "raw_start", "fitted_start"])
    for rank, (_, fields) in enumerate(sorted(ranked), 1):
        writer.writerow([rank, *fields])


def family_pattern(rows):
    """Compare every row relative to the first site, including check-only rows."""
    ordered = sorted(rows, key=lambda r: int(r["offset"], 0))
    base = int(ordered[0]["offset"], 0)
    pattern = []
    for row in ordered:
        inserted_refs = parse_relocation_spec(row.get("insert_after_relocations"))
        pattern.append((int(row["offset"], 0) - base,
                        signature(row, "expected"), signature(row, "replacement"),
                        parse_optional_bool(row["omit"]),
                        parse_optional_word(row["insert_after"]),
                        None if inserted_refs is None else tuple(inserted_refs)))
    return base, tuple(pattern)


def report_families(groups, owners):
    families = defaultdict(list)
    for key, rows in groups.items():
        base, pattern = family_pattern(rows)
        families[pattern].append((key, base))
    ranked = []
    for members in families.values():
        if len(members) < 2:
            continue
        members.sort()
        rows = groups[members[0][0]]
        kind, edits, span = classify(rows)
        if edits:
            ranked.append((-len(members), edits, span, members, kind, len(rows)))

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["family", "members", "class", "edits_each", "span_words",
                     "rows_each", "section", "filename", "function", "first_offset"])
    for rank, (size, edits, span, members, kind, count) in enumerate(sorted(ranked), 1):
        for key, base in members:
            writer.writerow([rank, -size, kind, edits, span, count,
                             owners[key]["section"], *key, hex(base)])


def report_stack(groups, owners):
    """Report explicit SP-relative changes with unchanged register fields."""
    ops = {9: "addiu", 25: "daddiu", 32: "lb", 33: "lh", 35: "lw",
           36: "lbu", 37: "lhu", 39: "lwu", 40: "sb", 41: "sh", 43: "sw",
           49: "lwc1", 53: "ldc1", 55: "ld", 57: "swc1", 61: "sdc1", 63: "sd"}
    ranked = []
    for key, rows in groups.items():
        kind, edits, _ = classify(rows)
        if kind == "length edits":
            continue
        sites = []
        for row in rows:
            a, refs = signature(row, "expected")
            b, target_refs = signature(row, "replacement")
            if a == b or a >> 16 != b >> 16 or refs != () or target_refs != ():
                continue
            op, base, reg = a >> 26, (a >> 21) & 31, (a >> 16) & 31
            if base != 29 or op not in ops or (op in (9, 25) and reg == 29):
                continue
            prefix = "f" if op in (49, 53, 57, 61) else "r"
            sites.append((int(row["offset"], 0), ops[op], prefix + str(reg),
                          signed_offset(a), signed_offset(b)))
        if sites:
            ranked.append((edits - len(sites), edits, key, sorted(sites)))

    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["rank", "other_edits", "edits", "section", "filename",
                     "function", "offset", "op", "register", "raw_sp", "retail_sp", "delta"])
    for rank, (other, edits, key, sites) in enumerate(sorted(ranked), 1):
        for offset, op, reg, raw, retail in sites:
            writer.writerow([rank, other, edits, owners[key]["section"], *key,
                             hex(offset), op, reg, hex(raw), hex(retail), retail - raw])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--families", action="store_true",
                      help="group repeated complete guard patterns by relative offset")
    mode.add_argument("--shifts", action="store_true",
                        help="rank contiguous moves of at least three words within eight words")
    mode.add_argument("--stack", action="store_true",
                      help="rank fixed-size groups by edits outside SP-relative offsets")
    args = parser.parse_args()
    with open("progress.csv", newline="") as stream:
        owners = {(r["filename"], r["function"]): r for r in csv.DictReader(stream)
                  if r["version"] == "us" and r["language"] == "c"}
    groups = defaultdict(list)
    with open("retail_word_patches.us.csv", newline="") as stream:
        for row in csv.DictReader(stream):
            groups[row["filename"], row["function"]].append(row)
    if args.families:
        return report_families(groups, owners)
    if args.stack:
        return report_stack(groups, owners)
    if args.shifts:
        return report_shifts(groups, owners)
    priority = ["permutation", "reversed comparison", "FP operand swap", "stack spill pair",
                "base displacement pair", "register fields", "relocation only", "mixed",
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
