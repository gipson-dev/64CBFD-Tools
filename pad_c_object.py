#!/usr/bin/env python3
"""Re-space functions in a C object toward their retail addresses.

IDO emits one contiguous .text section per source file. A non-matching
function that is shorter than retail therefore moves every later function in
the object, even when those later functions compile byte-for-byte.  This tool
keeps every compiled instruction and relocation intact while inserting zero
filled gaps before functions at their retail-relative addresses. Oversized
non-matching functions keep their full compiled bodies in section-local
overflow regions and use short in-slot jump trampolines, preventing them from
displacing later functions. An optional guarded table can replace known
compiler-scheduling words, insert a scheduling word and its relocations, or
omit a redundant word after verifying the compiled input value. Patches may
also move relocations when both the expected and replacement lists are
declared explicitly.
"""

import argparse
import csv
import re
from pathlib import Path

from pad_generated_object import (add_literal_objects, ordered_relocation_offsets,
                                  parse_literal_objects, parse_object)


def load_layout(path, filename):
    rows = []
    with Path(path).open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["filename"] != filename:
                continue
            rows.append({
                "name": row["function"],
                "address": int(row["address"], 16),
                "end": int(row["end"], 16),
                "section": row["section"],
            })
    if not rows:
        raise ValueError(f"no retail layout rows for {filename}")
    if len({row["section"] for row in rows}) != 1:
        raise ValueError(f"{filename} spans multiple retail sections")
    return sorted(rows, key=lambda row: row["address"])


def load_word_patches(path, filename):
    if path is None:
        return {}

    patches = {}
    with Path(path).open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["filename"] != filename:
                continue
            key = (row["function"], int(row["offset"], 0))
            if key in patches:
                raise ValueError(
                    f"duplicate word patch for {key[0]} at 0x{key[1]:X}"
                )
            insert_after = parse_optional_word(row.get("insert_after"))
            insert_after_relocations = parse_relocation_spec(
                row.get("insert_after_relocations")
            )
            if insert_after is None and insert_after_relocations is not None:
                raise ValueError(
                    f"word patch for {key[0]} at 0x{key[1]:X} declares "
                    "inserted relocations without an inserted word"
                )
            omit = (row.get("omit") or "").strip().lower() in {
                "1", "true", "yes"
            }
            if omit and insert_after is not None:
                raise ValueError(
                    f"word patch for {key[0]} at 0x{key[1]:X} cannot omit "
                    "and insert after the same word"
                )
            patches[key] = {
                "expected": int(row["expected"], 0),
                "replacement": int(row["replacement"], 0),
                "expected_relocations": parse_relocation_spec(
                    row.get("expected_relocations")
                ),
                "replacement_relocations": parse_relocation_spec(
                    row.get("replacement_relocations")
                ),
                "insert_after": insert_after,
                "insert_after_relocations": insert_after_relocations or [],
                "omit": omit,
                "note": row.get("note", ""),
            }
            if ((patches[key]["expected_relocations"] is None) !=
                    (patches[key]["replacement_relocations"] is None)):
                raise ValueError(
                    f"word patch for {key[0]} at 0x{key[1]:X} must declare "
                    "both relocation fields"
                )
    return patches


def parse_optional_word(value):
    if value is None or not value.strip():
        return None
    return int(value, 0)


def parse_relocation_spec(value):
    if value is None or not value.strip():
        return None
    if value.strip() == "-":
        return []

    relocations = []
    for item in value.split(";"):
        relocation_type, separator, symbol = item.strip().partition(":")
        if not separator or not relocation_type or not symbol:
            raise ValueError(f"invalid relocation specification: {value}")
        relocations.append((relocation_type, symbol))
    return relocations


def join_slot_tail(compiled, retail, owner, tail):
    """Keep adjacent C entries in one recorded slot without synthesizing code."""
    rows = {row["name"]: row for row in retail}
    if owner not in rows or tail in rows or owner not in compiled or tail not in compiled:
        raise ValueError(f"unknown slot owner or invalid tail: {owner}={tail}")
    row = rows[owner]
    first, last = compiled[owner], compiled[tail]
    split = row["address"] + first["size"]
    if (tail != f"func_{split:08X}" or first["section"] != last["section"]
            or first["value"] + first["size"] != last["value"]
            or first["size"] <= 0 or last["size"] <= 0 or split + last["size"] != row["end"]):
        raise ValueError(f"slot tail boundary changed: {owner}={tail}")
    compiled[owner] = dict(first, size=first["size"] + last["size"])
    del compiled[tail]


def retain_final_alignment(row, text, symbol, relocations):
    """Include only existing IDO section padding needed by the final retail slot."""
    end = symbol["value"] + symbol["size"]
    size = row["end"] - row["address"]
    needed = size - symbol["size"]
    if (symbol["size"] <= 0 or symbol["size"] % 4 or end % 4
            or row["address"] % 4 or row["end"] % 16
            or not 0 < needed <= len(text) - end
            or len(text) != (end + 15) & ~15
            or any(text[end:]) or any(offset >= end for offset in relocations)):
        raise ValueError(f"invalid compiler alignment after {row['name']}")
    return dict(symbol, size=size)


def emit_padded_assembly(
    object_path,
    layout_path,
    filename,
    rodata_symbol=None,
    word_patches_path=None,
    function_objects=None,
    preserve_relocation_order=(),
    literal_objects=(),
    slot_tails=(),
    final_alignment=False,
    fixed_literal_patches=(),
    function_rodata=None,
    bss_symbol=None,
):
    if bss_symbol is None:
        text, compiled, relocations = parse_object(object_path)
    else:
        text, compiled, relocations = parse_object(object_path, bss_symbol=bss_symbol)
    retail = load_layout(layout_path, filename)
    for spec in slot_tails:
        owner, _, tail = spec.partition("=")
        if owner in (function_objects or {}) or tail in (function_objects or {}):
            raise ValueError(f"slot tail cannot use an override: {spec}")
        join_slot_tail(compiled, retail, owner, tail)
    function_sources = {
        name: (text, symbol, relocations)
        for name, symbol in compiled.items()
    }
    declared_names = {row["name"] for row in retail}
    function_rodata = function_rodata or {}
    if function_rodata.keys() - (function_objects or {}).keys():
        raise ValueError("function rodata requires a matching function override")
    for name, override_path in (function_objects or {}).items():
        override_text, override_functions, override_relocations = parse_object(
            override_path
        )
        if name not in override_functions:
            raise ValueError(f"{name} not found in override object {override_path}")
        if name not in compiled and name not in declared_names:
            raise ValueError(f"{name} absent from primary object and retail layout")
        if name in function_rodata:
            # A separately compiled function can have its own constant pool
            # even when the main object binds .rodata to a jump table.
            base = function_rodata[name]
            symbol = override_functions[name]
            start = symbol["value"]
            if not re.fullmatch(r"[A-Za-z_]\w*", base) or not any(
                start <= offset < start + symbol["size"] and
                any(target == ".rodata" for _, target in entries)
                for offset, entries in override_relocations.items()
            ):
                raise ValueError(f"invalid or unused .rodata binding for {name}")
            override_relocations = {
                offset: [(kind, base if target == ".rodata" else target)
                         for kind, target in entries]
                for offset, entries in override_relocations.items()
            }
        function_sources[name] = (
            override_text,
            override_functions[name],
            override_relocations,
        )
    word_patches = load_word_patches(word_patches_path, filename)
    literal_bases = add_literal_objects(function_sources, literal_objects)
    for spec in slot_tails:
        owner, tail = spec.split("=")
        if any(name in (owner, tail) for name, _ in word_patches):
            raise ValueError(f"slot tail requires unpatched C: {spec}")
    fixed = set(fixed_literal_patches)
    if fixed - literal_bases.keys():
        raise ValueError("fixed literal patches require a named literal object")
    ordered = set(preserve_relocation_order) | literal_bases.keys()
    missing = ordered - function_sources.keys()
    if missing:
        raise ValueError(f"unknown relocation-order functions: {sorted(missing)}")
    applied_patches = set()
    retail_names = {row["name"] for row in retail}
    section = retail[0]["section"]
    for name in sorted(set(compiled) - retail_names):
        match = re.fullmatch(r"func_([0-9A-Fa-f]{8})", name)
        if not match:
            continue
        address = int(match.group(1), 16)
        retail.append({
            "name": name,
            "address": address,
            "end": address + compiled[name]["size"],
            "section": section,
        })
    retail.sort(key=lambda row: row["address"])
    for row, next_row in zip(retail, retail[1:]):
        row["end"] = min(row["end"], next_row["address"])
    retail_names = {row["name"] for row in retail}
    compiled_names = set(function_sources)
    if retail_names != compiled_names:
        raise ValueError(
            f"function mismatch for {filename}: "
            f"missing={sorted(retail_names - compiled_names)}, "
            f"extra={sorted(compiled_names - retail_names)}"
        )

    if final_alignment:
        last = retail[-1]
        name = last["name"]
        if (name not in compiled or name in (function_objects or {})
                or any(fn == name for fn, _ in word_patches)
                or any(spec.startswith(name + "=") for spec in slot_tails)
                or any(other["value"] + other["size"] > compiled[name]["value"]
                       for key, other in compiled.items() if key != name)):
            raise ValueError(f"alignment requires a final unpatched primary function: {name}")
        symbol = retain_final_alignment(last, text, compiled[name], relocations)
        function_sources[name] = (text, symbol, relocations)

    base = retail[0]["address"]
    retail_end = max(row["end"] for row in retail) - base
    output = [
        '.section .text, "ax"',
        ".set noat",
        ".set noreorder",
        ".set gp=64",
        "",
        f"/* C-compiled functions re-spaced using {Path(layout_path).name}. */",
        "",
    ]
    current = 0
    overflow = []

    for row in retail:
        source_text, symbol, source_relocations = function_sources[row["name"]]
        desired = row["address"] - base
        target = max(current, desired)
        if target > current:
            output.append(f".space 0x{target - current:X}, 0")

        name = row["name"]
        output.extend((f".globl {name}", f".type {name}, @function", f"{name}:"))
        start = symbol["value"]
        retail_size = row["end"] - row["address"]
        inserted_size = sum(
            4
            for (patch_name, _), patch in word_patches.items()
            if patch_name == name and patch["insert_after"] is not None
        )
        omitted_size = sum(
            4
            for (patch_name, _), patch in word_patches.items()
            if patch_name == name and patch["omit"]
        )
        emitted_size = symbol["size"] + inserted_size - omitted_size
        if name in ordered:
            if name in fixed:
                # Check the original sites before moving directives to the start.
                # Ordinary emission below still checks every expected opcode.
                edits = [p for (fn, _), p in word_patches.items() if fn == name]
                if (not edits or emitted_size > retail_size or
                        any(p["omit"] or p["insert_after"] is not None or
                            p["expected_relocations"] != [] or
                            p["replacement_relocations"] != [] for p in edits)):
                    raise ValueError(f"{name} requires fixed, relocation-free in-slot edits")
                ordered_relocation_offsets(name, start, emitted_size, source_relocations, word_patches)
            elif emitted_size > retail_size or any(fn == name for fn, _ in word_patches):
                raise ValueError(f"{name} requires an unpatched, in-slot body")
            # MIPS HI16 uses the next matching LO16 in relocation table order.
            # Sorting by instruction address can pair it with a different addend.
            # Anchor each directive at the function start before emitting words.
            for offset, entries in source_relocations.items():
                if start <= offset < start + emitted_size:
                    for kind, target_symbol in entries:
                        if target_symbol == ".rodata":
                            target_symbol = literal_bases.get(name, rodata_symbol) or target_symbol
                        output.append(
                            f".reloc .+0x{offset - start:X}, {kind}, {target_symbol}"
                        )
            source_relocations = {}
        if emitted_size > retail_size:
            if retail_size < 8:
                raise ValueError(
                    f"{name} has only {retail_size} retail bytes for a trampoline"
                )
            overflow_name = f"__retail_overflow_{name}"
            for relative in range(0, retail_size, 4):
                word = 0x08000000 if relative == 0 else 0
                word_relocations = (
                    [("R_MIPS_26", overflow_name)] if relative == 0 else []
                )
                patch_key = (name, relative)
                patch = word_patches.get(patch_key)
                if patch is not None:
                    if patch["insert_after"] is not None:
                        raise ValueError(
                            f"overflow trampoline patch for {name}+0x{relative:X} "
                            "cannot insert a word"
                        )
                    if word != patch["expected"]:
                        raise ValueError(
                            f"stale overflow word patch for {name}+0x{relative:X}: "
                            f"expected 0x{patch['expected']:08X}, "
                            f"generated 0x{word:08X}"
                        )
                    expected_relocations = patch["expected_relocations"]
                    if (expected_relocations is not None and
                            word_relocations != expected_relocations):
                        raise ValueError(
                            f"stale overflow relocations for {name}+0x{relative:X}: "
                            f"expected {expected_relocations}, "
                            f"generated {word_relocations}"
                        )
                    if expected_relocations is not None:
                        word_relocations = patch["replacement_relocations"]
                    word = patch["replacement"]
                    applied_patches.add(patch_key)
                for relocation_name, relocation_symbol in word_relocations:
                    output.append(
                        f".reloc ., {relocation_name}, {relocation_symbol}"
                    )
                output.append(f".word 0x{word:08X}")
            overflow.append(
                (overflow_name, source_text, symbol, source_relocations)
            )
            emitted_size = retail_size
        else:
            for relative in range(0, symbol["size"], 4):
                compact_offset = start + relative
                word_relocations = list(source_relocations.get(compact_offset, []))
                word = int.from_bytes(
                    source_text[compact_offset:compact_offset + 4], "big"
                )
                patch_key = (name, relative)
                patch = word_patches.get(patch_key)
                if patch is not None:
                    if word != patch["expected"]:
                        raise ValueError(
                            f"stale word patch for {name}+0x{relative:X}: "
                            f"expected 0x{patch['expected']:08X}, "
                            f"compiled 0x{word:08X}"
                        )
                    expected_relocations = patch["expected_relocations"]
                    if (expected_relocations is not None and
                            word_relocations != expected_relocations):
                        raise ValueError(
                            f"stale relocations for {name}+0x{relative:X}: "
                            f"expected {expected_relocations}, "
                            f"compiled {word_relocations}"
                        )
                    if expected_relocations is not None:
                        word_relocations = patch["replacement_relocations"]
                    applied_patches.add(patch_key)
                    if patch["omit"]:
                        continue
                    word = patch["replacement"]
                for relocation_name, relocation_symbol in word_relocations:
                    if (
                        rodata_symbol is not None
                        and relocation_symbol == ".rodata"
                    ):
                        relocation_symbol = rodata_symbol
                    output.append(
                        f".reloc ., {relocation_name}, {relocation_symbol}"
                    )
                output.append(f".word 0x{word:08X}")
                if patch is not None and patch["insert_after"] is not None:
                    for relocation_name, relocation_symbol in patch[
                        "insert_after_relocations"
                    ]:
                        output.append(
                            f".reloc ., {relocation_name}, {relocation_symbol}"
                        )
                    output.append(f".word 0x{patch['insert_after']:08X}")
        output.extend((f".size {name}, . - {name}", ""))
        current = target + emitted_size

    if retail_end > current:
        output.append(f".space 0x{retail_end - current:X}, 0")
    if overflow:
        output.extend(("", f'.section .{section}_overflow, "ax"', ""))
        for overflow_name, source_text, symbol, source_relocations in overflow:
            output.extend((f".type {overflow_name}, @function", f"{overflow_name}:"))
            start = symbol["value"]
            for relative in range(0, symbol["size"], 4):
                compact_offset = start + relative
                for relocation_name, relocation_symbol in source_relocations.get(
                    compact_offset, []
                ):
                    if (
                        rodata_symbol is not None
                        and relocation_symbol == ".rodata"
                    ):
                        relocation_symbol = rodata_symbol
                    output.append(
                        f".reloc ., {relocation_name}, {relocation_symbol}"
                    )
                word = int.from_bytes(
                    source_text[compact_offset:compact_offset + 4], "big"
                )
                output.append(f".word 0x{word:08X}")
            output.extend((f".size {overflow_name}, . - {overflow_name}", ""))
    unapplied_patches = set(word_patches) - applied_patches
    if unapplied_patches:
        formatted = ", ".join(
            f"{name}+0x{offset:X}" for name, offset in sorted(unapplied_patches)
        )
        raise ValueError(f"word patches were not applied: {formatted}")
    output.append("")
    return "\n".join(output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("object", help="compact C-compiled relocatable object")
    parser.add_argument("layout", help="retail function layout CSV")
    parser.add_argument("filename", help="progress filename key")
    parser.add_argument("output", help="padded assembly output")
    parser.add_argument(
        "--bss-symbol",
        help="retail symbol corresponding to offset zero of the primary compact .bss",
    )
    parser.add_argument(
        "--rodata-symbol",
        help="retail symbol corresponding to offset zero of compact .rodata",
    )
    parser.add_argument(
        "--word-patches",
        help="CSV of guarded compiled-word replacements",
    )
    parser.add_argument(
        "--preserve-relocation-order",
        action="append",
        default=[],
        metavar="FUNCTION",
        help="retain compiler relocation order for an unpatched in-slot function",
    )
    parser.add_argument(
        "--function-rodata", action="append", default=[], metavar="NAME=SYMBOL",
        help="bind .rodata for one --function-object override",
    )
    parser.add_argument(
        "--function-object",
        action="append",
        default=[],
        metavar="NAME=OBJECT",
        help="take one function from an alternate compact object",
    )
    parser.add_argument(
        "--fixed-literal-patches", action="append", default=[], metavar="FUNCTION",
        help="allow fixed-width edits away from relocation sites in a literal object",
    )
    parser.add_argument(
        "--literal-object", action="append", default=[], metavar="SYMBOL=OBJECT",
        help="add a separately compiled function with its own read-only section base",
    )
    parser.add_argument(
        "--slot-tail", action="append", default=[], metavar="OWNER=TAIL",
        help="preserve two contiguous compiler functions in one retail layout slot",
    )
    parser.add_argument(
        "--retain-final-alignment", action="store_true",
        help="keep existing IDO text alignment inside the last retail symbol",
    )
    args = parser.parse_args()
    function_rodata = {}
    for value in args.function_rodata:
        name, _, base = value.partition("=")
        if not name or not base or name in function_rodata:
            parser.error("--function-rodata requires a unique NAME=SYMBOL")
        function_rodata[name] = base
    function_objects = {}
    for value in args.function_object:
        name, separator, path = value.partition("=")
        if not separator or not name or not path:
            parser.error("--function-object must be NAME=OBJECT")
        if name in function_objects:
            parser.error(f"duplicate --function-object for {name}")
        function_objects[name] = path
    Path(args.output).write_text(
        emit_padded_assembly(
            args.object,
            args.layout,
            args.filename,
            bss_symbol=args.bss_symbol,
            rodata_symbol=args.rodata_symbol,
            word_patches_path=args.word_patches,
            function_objects=function_objects,
            function_rodata=function_rodata,
            slot_tails=args.slot_tail,
            final_alignment=args.retain_final_alignment,
            literal_objects=parse_literal_objects(parser, args),
            fixed_literal_patches=args.fixed_literal_patches,
            preserve_relocation_order=args.preserve_relocation_order,
        ),
        newline="\n",
    )


if __name__ == "__main__":
    main()
