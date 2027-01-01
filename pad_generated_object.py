#!/usr/bin/env python3
"""Re-space generated C functions at their retail text addresses.

The generated game slices intentionally contain small, non-matching C
placeholders. Compiling them normally packs every function together and
changes the addresses of every later symbol. This tool reads the compiler's
relocatable ELF object, keeps each function's compiled instruction bytes and
relocations, and emits assembly that places those bytes at the function's
original offset from the preserved raw-assembly slice. The gaps are zero-filled
MIPS nops. Exported jump-table labels are restored at their retail offsets too.
Explicit NAME=OWNER+OFFSET metadata can retain an interior glabel inside its
owner without requiring a separate compiled function body for that label.

The result is still C-derived code: inter-function layout is restored, and an
optional guarded table can replace, insert, or omit scheduling words and their
relocations while enforcing each function's retail span.
"""

import argparse
import csv
import re
import struct
from collections import defaultdict
from pathlib import Path


ELF_HEADER = struct.Struct(">16sHHIIIIIHHHHHH")
SECTION_HEADER = struct.Struct(">IIIIIIIIII")
SYMBOL = struct.Struct(">IIIBBH")
RELOCATION = struct.Struct(">II")

SHT_REL = 9
STT_FUNC = 2

RELOCATION_NAMES = {
    2: "R_MIPS_32",
    4: "R_MIPS_26",
    5: "R_MIPS_HI16",
    6: "R_MIPS_LO16",
    # Original shared collision frames branch to labels in neighboring bodies.
    # Preserve the linker-relative branch so padding can relocate both ends.
    10: "R_MIPS_PC16",
}


def read_c_string(data, offset):
    end = data.find(b"\0", offset)
    if end < 0:
        raise ValueError("unterminated ELF string")
    return data[offset:end].decode("ascii")


def parse_object(path, *, bss_symbol=None, data_symbol=None):
    data = Path(path).read_bytes()
    header = ELF_HEADER.unpack_from(data)
    ident = header[0]
    if ident[:4] != b"\x7fELF" or ident[4] != 1 or ident[5] != 2:
        raise ValueError(f"{path} is not a 32-bit big-endian ELF object")

    section_offset = header[6]
    section_entry_size = header[11]
    section_count = header[12]
    section_names_index = header[13]
    if section_entry_size != SECTION_HEADER.size:
        raise ValueError(f"unsupported section header size {section_entry_size}")

    sections = []
    for index in range(section_count):
        values = SECTION_HEADER.unpack_from(
            data, section_offset + index * section_entry_size
        )
        sections.append({
            "index": index,
            "name_offset": values[0],
            "type": values[1],
            "flags": values[2],
            "offset": values[4],
            "size": values[5],
            "link": values[6],
            "info": values[7],
            "entry_size": values[9],
        })

    section_names = sections[section_names_index]
    section_name_data = data[
        section_names["offset"]:section_names["offset"] + section_names["size"]
    ]
    for section in sections:
        section["name"] = read_c_string(section_name_data, section["name_offset"])

    by_name = {section["name"]: section for section in sections}
    text = by_name[".text"]
    symtab = by_name[".symtab"]
    strtab = sections[symtab["link"]]
    string_data = data[strtab["offset"]:strtab["offset"] + strtab["size"]]

    symbols = []
    entry_size = symtab["entry_size"] or SYMBOL.size
    for offset in range(symtab["offset"], symtab["offset"] + symtab["size"], entry_size):
        values = SYMBOL.unpack_from(data, offset)
        symbols.append({
            "name": read_c_string(string_data, values[0]),
            "value": values[1],
            "size": values[2],
            "type": values[3] & 0xF,
            "section": values[5],
        })

    # Text-only slices reference data owned by the retail linker layout.
    # Bind section symbols as units. Preserve every compiler addend.
    bases = {}
    for name, target, section_type, description in (
        (".bss", bss_symbol, 8, "SHT_NOBITS"),
        (".data", data_symbol, 1, "SHT_PROGBITS"),
    ):
        if target is None:
            continue
        section = by_name.get(name)
        if (not section or section["type"] != section_type
                or section["flags"] != 3 or not section["size"]):
            raise ValueError(f"expected nonempty writable {description} {name}")
        matches = [i for i, sym in enumerate(symbols)
                   if sym["section"] == section["index"] and sym["type"] == 3
                   and sym["value"] == 0 and sym["name"] == name]
        if len(matches) != 1 or not re.fullmatch(r"[A-Za-z_]\w*", target):
            raise ValueError(f"invalid {name} section binding")
        bases[matches[0]] = (name, target)

    relocations = defaultdict(list)
    for section in sections:
        if section["type"] != SHT_REL or section["info"] != text["index"]:
            continue
        entry_size = section["entry_size"] or RELOCATION.size
        for offset in range(
            section["offset"], section["offset"] + section["size"], entry_size
        ):
            relocation_offset, info = RELOCATION.unpack_from(data, offset)
            symbol_index = info >> 8
            relocation_type = info & 0xFF
            if relocation_type not in RELOCATION_NAMES:
                raise ValueError(
                    f"unsupported relocation type {relocation_type} at "
                    f"0x{relocation_offset:X}"
                )
            if symbol_index in bases:
                name, symbol_name = bases[symbol_index]
                if RELOCATION_NAMES[relocation_type] not in ("R_MIPS_HI16", "R_MIPS_LO16"):
                    raise ValueError(f"unsupported {name} section reference")
            else:
                symbol_name = symbols[symbol_index]["name"]
            relocations[relocation_offset].append(
                (RELOCATION_NAMES[relocation_type], symbol_name)
            )

    functions = {
        symbol["name"]: symbol
        for symbol in symbols
        if symbol["type"] == STT_FUNC
        and symbol["section"] == text["index"]
        and symbol["size"]
    }
    text_data = data[text["offset"]:text["offset"] + text["size"]]
    return text_data, functions, relocations


def parse_internal_label_specs(values):
    """Read explicit NAME=OWNER+OFFSET declarations; never infer ownership."""
    result = {}
    symbol = r"[A-Za-z_.$][A-Za-z0-9_.$]*"
    pattern = re.compile(rf"({symbol})=({symbol})\+(0[xX][0-9A-Fa-f]+|[0-9]+)")
    for value in values:
        match = pattern.fullmatch(value)
        if not match:
            raise ValueError("--internal-label must be NAME=OWNER+OFFSET")
        name, owner, offset = match.groups()
        offset = int(offset, 16 if offset.lower().startswith("0x") else 10)
        if name == owner or offset <= 0 or offset % 4:
            raise ValueError(f"invalid internal label declaration: {value}")
        if name in result:
            raise ValueError(f"duplicate internal label declaration: {name}")
        result[name] = (owner, offset)
    return result


def fold_internal_labels(path, functions, jump_labels, internal_labels):
    """Check original glabel/endlabel evidence before folding an interior entry.

    The declared offset is measured in retail bytes, not compact-object bytes.
    The original global symbol remains exported as a zero-sized function label.
    """
    if not internal_labels:
        return functions, jump_labels
    text = Path(path).read_text()
    functions = dict(functions)
    jump_labels = {address: list(names) for address, names in jump_labels.items()}
    for name, declaration in internal_labels.items():
        if (not isinstance(name, str) or not isinstance(declaration, (tuple, list))
                or len(declaration) != 2):
            raise ValueError(f"invalid internal label declaration: {name}")
        owner, offset = declaration
        if (not isinstance(owner, str) or not isinstance(offset, int)
                or isinstance(offset, bool) or offset <= 0 or offset % 4
                or name == owner or owner in internal_labels):
            raise ValueError(f"invalid internal label owner/offset: {name}")
        if name not in functions or owner not in functions:
            raise ValueError(f"unknown retail internal label or owner: {name}={owner}")
        if functions[name] != functions[owner] + offset:
            raise ValueError(f"stale retail internal label offset: {name}")
        if re.search(r"^\s*endlabel\s+" + re.escape(name) + r"\s*$", text, re.M):
            raise ValueError(f"internal label has a separate original boundary: {name}")
        starts = list(re.finditer(r"^\s*glabel\s+" + re.escape(owner) + r"\s*$", text, re.M))
        ends = list(re.finditer(r"^\s*endlabel\s+" + re.escape(owner) + r"\s*$", text, re.M))
        if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
            raise ValueError(f"missing unique original function boundary: {owner}")
        body = text[starts[0].end():ends[0].start()]
        labels = list(re.finditer(r"^\s*glabel\s+" + re.escape(name) + r"\s*$", body, re.M))
        addresses = [int(m[1], 16) for m in re.finditer(
            r"/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+[0-9A-Fa-f]{8}\s*\*/", body)]
        if (len(labels) != 1 or not addresses or min(addresses) != functions[owner]
                or not functions[owner] < functions[name] <= max(addresses)):
            raise ValueError(f"label is outside the original owner body: {name}")
        if any(name in names for names in jump_labels.values()):
            raise ValueError(f"duplicate original internal label export: {name}")
        jump_labels.setdefault(functions[name], []).append(name)
        del functions[name]
    return functions, jump_labels


def parse_retail_slice(path, internal_labels=None):
    instruction = re.compile(
        r"/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+"
        r"[0-9A-Fa-f]{8}\s*\*/"
    )
    label = re.compile(r"^\s*(glabel|jlabel)\s+(\S+)")
    pending = []
    functions = {}
    jump_labels = defaultdict(list)
    addresses = []

    for line in Path(path).read_text().splitlines():
        match = label.match(line)
        if match:
            pending.append((match.group(1), match.group(2)))
            continue
        match = instruction.search(line)
        if not match:
            continue
        address = int(match.group(2), 16)
        addresses.append(address)
        for kind, name in pending:
            if kind == "glabel":
                functions[name] = address
            else:
                jump_labels[address].append(name)
        pending.clear()

    if pending:
        raise ValueError(f"labels without instructions in {path}: {pending}")
    if not addresses or not functions:
        raise ValueError(f"no text functions found in {path}")
    functions, jump_labels = fold_internal_labels(
        path, functions, jump_labels, internal_labels)
    return min(addresses), max(addresses) + 4, functions, jump_labels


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


def parse_optional_word(value):
    if value is None or not value.strip():
        return None
    return int(value, 0)


def parse_optional_bool(value):
    if value is None or not value.strip():
        return False
    normalized = value.strip().lower()
    if normalized in ("1", "true", "yes"):
        return True
    if normalized in ("0", "false", "no"):
        return False
    raise ValueError(f"invalid boolean value: {value}")


def load_word_patches(path, filename):
    if path is None:
        return {}
    if not filename:
        raise ValueError("--filename is required with --word-patches")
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
            expected_relocations = parse_relocation_spec(
                row.get("expected_relocations")
            )
            replacement_relocations = parse_relocation_spec(
                row.get("replacement_relocations")
            )
            if ((expected_relocations is None) !=
                    (replacement_relocations is None)):
                raise ValueError(
                    f"word patch for {key[0]} at 0x{key[1]:X} must declare "
                    "both relocation fields"
                )
            insert_after = parse_optional_word(row.get("insert_after"))
            insert_after_relocations = parse_relocation_spec(
                row.get("insert_after_relocations")
            )
            omit = parse_optional_bool(row.get("omit"))
            if insert_after is None and insert_after_relocations is not None:
                raise ValueError(
                    f"word patch for {key[0]} at 0x{key[1]:X} declares "
                    "inserted relocations without an inserted word"
                )
            if omit and insert_after is not None:
                raise ValueError(
                    f"word patch for {key[0]} at 0x{key[1]:X} cannot both "
                    "omit and insert a word"
                )
            patches[key] = {
                "expected": int(row["expected"], 0),
                "replacement": int(row["replacement"], 0),
                "expected_relocations": expected_relocations,
                "replacement_relocations": replacement_relocations,
                "insert_after": insert_after,
                "insert_after_relocations": insert_after_relocations or [],
                "omit": omit,
            }
    return patches


def add_literal_objects(function_sources, literal_objects, internal_labels=None):
    literal_bases = {}
    for base, path in literal_objects:
        body, symbols, refs = parse_object(path)
        if len(symbols) != 1:
            raise ValueError(f"expected one function in {path}")
        name, symbol = next(iter(symbols.items()))
        if name in function_sources or (internal_labels and name in internal_labels):
            raise ValueError(f"duplicate function {name} in {path}")
        if not any(target == ".rodata" for rows in refs.values() for _, target in rows):
            raise ValueError(f"missing literal references in {path}")
        function_sources[name] = (body, symbol, refs)
        literal_bases[name] = base
    return literal_bases


def parse_literal_objects(parser, args):
    literal_objects = []
    for value in args.literal_object:
        base, _, path = value.partition("=")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", base) or not path:
            parser.error("--literal-object must be SYMBOL=OBJECT")
        literal_objects.append((base, path))
    return literal_objects


def ordered_relocation_offsets(name, start, size, relocations, patches):
    """Map input sites to output offsets without changing ELF pair order."""
    sites = {pc - start for pc in relocations if start <= pc < start + size}
    shifts = []
    for (function, offset), patch in patches.items():
        if function != name:
            continue
        if (offset in sites or patch["expected_relocations"] or
                patch["replacement_relocations"] or patch["insert_after_relocations"]):
            raise ValueError(f"{name} patch at 0x{offset:X} touches an ordered relocation")
        if patch["omit"]:
            shifts.append((offset, -4))
        elif patch["insert_after"] is not None:
            shifts.append((offset, 4))
    return {site: site + sum(delta for at, delta in shifts if at < site)
            for site in sites}


def emit_padded_assembly(
    object_path,
    retail_path,
    function_objects=None,
    word_patches_path=None,
    filename=None,
    rodata_symbol=None,
    internal_labels=None,
    preserve_relocation_order=(),
    literal_objects=(),
    bss_symbol=None,
    data_symbol=None,
):
    text, compiled, relocations = parse_object(
        object_path, bss_symbol=bss_symbol, data_symbol=data_symbol)
    if internal_labels and set(compiled) & set(internal_labels):
        raise ValueError(
            "internal labels must not have separate compiled function bodies: "
            + ", ".join(sorted(set(compiled) & set(internal_labels))))
    retail_start, retail_end, retail, jump_labels = parse_retail_slice(
        retail_path, internal_labels=internal_labels)
    word_patches = load_word_patches(word_patches_path, filename)
    applied_patches = set()
    function_sources = {
        name: (text, symbol, relocations)
        for name, symbol in compiled.items()
    }
    for name, override_path in (function_objects or {}).items():
        override_text, override_functions, override_relocations = parse_object(
            override_path
        )
        if name not in override_functions:
            raise ValueError(f"{name} not found in override object {override_path}")
        if name not in compiled:
            raise ValueError(f"{name} not found in primary object {object_path}")
        function_sources[name] = (
            override_text,
            override_functions[name],
            override_relocations,
        )

    # Each extra translation unit has its own IDO literal pool at offset zero.
    # Keep the original relocation records and all instruction addends intact.
    literal_bases = add_literal_objects(function_sources, literal_objects, internal_labels)

    missing = sorted(set(retail) - set(function_sources))
    extra = sorted(set(function_sources) - set(retail))
    if missing or extra:
        raise ValueError(
            f"function mismatch for {retail_path}: missing={missing}, extra={extra}"
        )

    ordered = set(preserve_relocation_order) | literal_bases.keys()
    missing = ordered - function_sources.keys()
    if missing:
        raise ValueError(f"unknown relocation-order functions: {sorted(missing)}")

    functions = sorted(
        (
            (address - retail_start, name, *function_sources[name])
            for name, address in retail.items()
        )
    )
    label_offsets = {
        address - retail_start: names for address, names in jump_labels.items()
    }
    slice_size = retail_end - retail_start
    output = [
        '.section .text, "ax"',
        ".set noat",
        ".set noreorder",
        ".set gp=64",
        "",
        f"/* C-compiled functions padded to retail layout from {Path(retail_path).name}. */",
        "",
    ]
    current = 0
    emitted_labels = set()

    def emit_labels(offset):
        for name in label_offsets.get(offset, []):
            if name in emitted_labels:
                continue
            output.append(f".globl {name}")
            if internal_labels and name in internal_labels:
                output.append(f".type {name}, @function")
            output.append(f"{name}:")
            if internal_labels and name in internal_labels:
                output.append(f".size {name}, 0")
            emitted_labels.add(name)

    def pad_to(target):
        nonlocal current
        for offset in sorted(
            value for value in label_offsets if current <= value < target
        ):
            if offset > current:
                output.append(f".space 0x{offset - current:X}, 0")
                current = offset
            emit_labels(offset)
        if target > current:
            output.append(f".space 0x{target - current:X}, 0")
            current = target

    for index, (target, name, source_text, symbol, source_relocations) in enumerate(
        functions
    ):
        pad_to(target)
        emit_labels(target)
        next_target = functions[index + 1][0] if index + 1 < len(functions) else slice_size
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
        if emitted_size > next_target - target:
            raise ValueError(
                f"patched {name} is 0x{emitted_size:X} bytes but its retail "
                f"span is only 0x{next_target - target:X}"
            )

        output.extend((f".globl {name}", f".type {name}, @function", f"{name}:"))
        start = symbol["value"]
        if name in ordered:
            mapped = ordered_relocation_offsets(
                name, start, symbol["size"], source_relocations, word_patches
            )
            # MIPS HI16 uses the next matching LO16 in relocation table order.
            # Sorting by instruction address can pair it with a different addend.
            # Anchor each directive at the function start before emitting words.
            for offset, entries in source_relocations.items():
                if start <= offset < start + symbol["size"]:
                    for kind, target_symbol in entries:
                        if target_symbol == ".rodata":
                            target_symbol = literal_bases.get(name, rodata_symbol) or target_symbol
                        output.append(
                            f".reloc .+0x{mapped[offset - start]:X}, {kind}, {target_symbol}"
                        )
            source_relocations = {}
        emitted_relative = 0
        for relative in range(0, symbol["size"], 4):
            emit_labels(target + emitted_relative)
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
            emitted_relative += 4
            if patch is not None and patch["insert_after"] is not None:
                emit_labels(target + emitted_relative)
                for relocation_name, relocation_symbol in patch[
                    "insert_after_relocations"
                ]:
                    if (
                        rodata_symbol is not None
                        and relocation_symbol == ".rodata"
                    ):
                        relocation_symbol = rodata_symbol
                    output.append(
                        f".reloc ., {relocation_name}, {relocation_symbol}"
                    )
                output.append(f".word 0x{patch['insert_after']:08X}")
                emitted_relative += 4
        current = target + emitted_size
        # The original FB600 symbol includes the final three alignment words.
        if name == "func_150CE740" and emitted_size == 1988 and next_target == current + 12:
            pad_to(next_target)
        output.append(f".size {name}, . - {name}")
        output.append("")

    pad_to(slice_size)
    emit_labels(slice_size)
    expected_labels = {name for names in jump_labels.values() for name in names}
    if emitted_labels != expected_labels:
        missing_labels = sorted(expected_labels - emitted_labels)
        raise ValueError(f"failed to emit jump labels: {missing_labels}")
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
    parser.add_argument("retail_asm", help="preserved raw assembly slice")
    parser.add_argument("output", help="padded assembly output")
    parser.add_argument(
        "--function-object",
        action="append",
        default=[],
        metavar="NAME=OBJECT",
        help="take one function from a separately compiled object",
    )
    parser.add_argument(
        "--word-patches",
        help="CSV of guarded compiled-word replacements",
    )
    parser.add_argument(
        "--filename",
        help="filename key used to select guarded word patches",
    )
    parser.add_argument("--data-symbol", help="Retail base of the primary object .data section")
    parser.add_argument("--bss-symbol", help="Retail base of the primary object .bss section")
    parser.add_argument(
        "--rodata-symbol",
        help="retail symbol corresponding to offset zero of compact .rodata",
    )
    parser.add_argument(
        "--preserve-relocation-order",
        action="append",
        default=[],
        metavar="FUNCTION",
        help="retain compiler relocation order for a function with edits to non-relocated instructions",
    )
    parser.add_argument(
        "--internal-label", action="append", default=[],
        metavar="NAME=OWNER+OFFSET",
        help="retain an original interior glabel without a separate C function",
    )
    parser.add_argument(
        "--literal-object", action="append", default=[], metavar="SYMBOL=OBJECT",
        help="add a separately compiled function with its own read-only section base",
    )
    args = parser.parse_args()
    literal_objects = parse_literal_objects(parser, args)
    try:
        internal_labels = parse_internal_label_specs(args.internal_label)
    except ValueError as error:
        parser.error(str(error))
    function_objects = {}
    for value in args.function_object:
        if "=" not in value:
            parser.error("--function-object must be NAME=OBJECT")
        name, path = value.split("=", 1)
        if not name or not path:
            parser.error("--function-object must be NAME=OBJECT")
        function_objects[name] = path
    Path(args.output).write_text(
        emit_padded_assembly(
            args.object,
            args.retail_asm,
            function_objects=function_objects,
            word_patches_path=args.word_patches,
            filename=args.filename,
            rodata_symbol=args.rodata_symbol,
            bss_symbol=args.bss_symbol,
            data_symbol=args.data_symbol,
            preserve_relocation_order=args.preserve_relocation_order,
            literal_objects=literal_objects,
            internal_labels=internal_labels,
        ),
        newline="\n",
    )


if __name__ == "__main__":
    main()
