"""Verify the complete compact actor/ring owner before rebinding its float literal."""
import argparse
import hashlib
import json
from pathlib import Path

if __package__:
    from .pad_generated_object import (
        ELF_HEADER, SECTION_HEADER, parse_object, read_c_string,
    )
else:
    from pad_generated_object import (
        ELF_HEADER, SECTION_HEADER, parse_object, read_c_string,
    )

NAME = "func_151987CC"
MANIFEST = "game_actor_ring_proximity_151987cc_manifest.json"
LITERAL = bytes.fromhex("451C4000000000000000000000000000")


def _sections(data):
    def chunk(offset, size):
        if offset < 0 or size < 0 or offset + size > len(data):
            raise ValueError("ELF section exceeds object")
        return data[offset:offset + size]

    if len(data) < ELF_HEADER.size:
        raise ValueError("Truncated ELF header")
    header = ELF_HEADER.unpack_from(data)
    if header[0][:7] != b"\x7fELF\x01\x02\x01" or header[1:3] != (1, 8):
        raise ValueError("Expected big-endian MIPS ELF32 relocatable object")
    if header[11] != SECTION_HEADER.size or not 0 < header[13] < header[12]:
        raise ValueError("Invalid ELF section table")
    table = chunk(header[6], header[12] * header[11])
    headers = list(SECTION_HEADER.iter_unpack(table))
    names_header = headers[header[13]]
    if names_header[1] != 3:
        raise ValueError("Expected ELF section-name string table")
    names = chunk(names_header[4], names_header[5])
    result = []
    for index, values in enumerate(headers):
        if values[0] >= len(names):
            raise ValueError("Invalid ELF section name")
        name = read_c_string(names, values[0])
        result.append((index, name, values))
    return result, chunk


def verify(path, owner_manifest=None):
    """Reject stale pool values, addends, code, ABI stub, or extra owner data."""
    path = Path(path)
    data = path.read_bytes()
    sections, chunk = _sections(data)
    pools = [(i, values) for i, name, values in sections if name == ".rodata"]
    if len(pools) != 1:
        raise ValueError("Expected exactly one compiler literal section")
    pool_index, pool = pools[0]
    if pool[1] != 1 or pool[2] != 2 or pool[5] != len(LITERAL):
        raise ValueError("Expected allocated, non-writable 16-byte literal pool")
    if chunk(pool[4], pool[5]) != LITERAL:
        raise ValueError("Literal bits, order, or zero alignment changed")
    if any(s[1] in (4, 9) and s[7] == pool_index and s[5]
           for _, _, s in sections):
        raise ValueError("Literal pool cannot own relocations")
    if any(s[2] & 2 and s[5] and name not in (".text", ".rodata", ".reginfo")
           for _, name, s in sections):
        raise ValueError("Unexpected allocated owner data")

    manifest_path = (Path(owner_manifest) if owner_manifest is not None
                     else Path(__file__).parent / "experiments" / MANIFEST)
    manifest = json.loads(manifest_path.read_bytes())
    text, functions, relocations = parse_object(path)
    expected_functions = manifest["raw_owner_functions"]
    if set(functions) != set(expected_functions):
        raise ValueError("Compact owner function set changed")
    if hashlib.sha256(text).hexdigest() != manifest["raw_text_sha256"]:
        raise ValueError("Compact owner text changed; requalify literal binding")
    for name, expected in expected_functions.items():
        symbol = functions[name]
        start, size = symbol["value"], symbol["size"]
        if (start, size) != (expected["value"], expected["size"]):
            raise ValueError("Compact owner function extent changed: " + name)
        if hashlib.sha256(text[start:start + size]).hexdigest() != expected["sha256"]:
            raise ValueError("Compiler body changed: " + name)
    actual = {str(at): [list(row) for row in rows]
              for at, rows in relocations.items()}
    if actual != manifest["raw_text_relocations"]:
        raise ValueError("Literal binding, addends, or helper relocations changed")
    base = functions[NAME]["value"]
    pool_refs = {at - base: rows for at, rows in relocations.items()
                 if any(name == ".rodata" for _, name in rows)}
    if pool_refs != {0x0C: [("R_MIPS_HI16", ".rodata")],
                     0x10: [("R_MIPS_LO16", ".rodata")]}:
        raise ValueError("Unexpected literal ownership or reference positions")
    return dict(function=NAME, verified=True, body_words=108,
                literal_bytes=4, discarded_zero_alignment_bytes=12,
                literal_bits="0x451C4000", retail_symbol="D_800A8ADC",
                complete_owner_pinned=True)


def bind_assembly(path, owner_manifest=None):
    """Transfer only the two verified zero-addend literal relocations."""
    verify(path, owner_manifest)
    text, functions, original_refs = parse_object(path)
    refs = {at: list(rows) for at, rows in original_refs.items()}
    base = functions[NAME]["value"]
    for offset in (0x0C, 0x10):
        at = base + offset
        if int.from_bytes(text[at:at + 4], "big") & 0xFFFF:
            raise ValueError("Nonzero literal relocation addend")
        kind, _ = refs[at][0]
        refs[at] = [(kind, "D_800A8ADC")]
    starts = {s["value"]: name for name, s in functions.items()}
    ends = {s["value"] + s["size"]: name for name, s in functions.items()}
    output = [".set noat", ".set noreorder", ".set gp=64", ".text"]
    for at in range(0, len(text), 4):
        if at in ends:
            output.append(".size " + ends[at] + ",.-" + ends[at])
        if at in starts:
            name = starts[at]
            output.extend([".globl " + name, ".type " + name + ",@function", name + ":"])
        for kind, name in refs.get(at, ()):
            output.append(".reloc ., " + kind + ", " + name)
        output.append(".word 0x" + text[at:at + 4].hex())
    if len(text) in ends:
        output.append(".size " + ends[len(text)] + ",.-" + ends[len(text)])
    return "\n".join(output) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("object", type=Path)
    parser.add_argument("--bind-assembly", type=Path)
    parser.add_argument("--owner-manifest", type=Path,
                        help="Explicit complete-owner profile after owner requalification")
    args = parser.parse_args()
    try:
        result = verify(args.object, args.owner_manifest)
        if args.bind_assembly:
            args.bind_assembly.write_text(bind_assembly(args.object, args.owner_manifest))
    except (ValueError, OSError) as error:
        parser.exit(1, "Proximity literal binding rejected: " + str(error) + "\n")
    print(json.dumps(result))
    return result


if __name__ == "__main__":
    main()
