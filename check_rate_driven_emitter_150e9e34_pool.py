"""Verify the complete compact emitter owner before rebinding its float literals."""
import argparse
import hashlib
import json
from pathlib import Path

if __package__:
    from .pad_generated_object import (
        ELF_HEADER,
        SECTION_HEADER,
        parse_object,
        read_c_string,
    )
else:
    from pad_generated_object import (
        ELF_HEADER,
        SECTION_HEADER,
        parse_object,
        read_c_string,
    )

NAME = "func_150E9E34"
PROVIDER = "func_150E9890"
MANIFEST = "game_rate_driven_emitter_150e9e34_manifest.json"
LITERAL = bytes.fromhex("3C23D70A000000000000000000000000")


# The complete provider contributes seven literals before the emitter's scale.
# Keep the old manifest for replaying the archived emitter-only qualification.
BURST_POOL = bytes.fromhex(
    "3a83126f3e4ccccd453e700044cd200044fde0003c23d70a38d1b7173c23d70a"
)
BURST_PAIRS = (
    (260, 264), (596, 600), (744, 748), (752, 756),
    (760, 764), (784, 788), (1032, 1036), (1548, 1600),
)


def _verify_burst(text, functions, relocations):
    sizes = {k: (v["value"], v["size"]) for k, v in functions.items()}
    if sizes != {PROVIDER: (0, 1444), NAME: (1444, 420)}:
        raise ValueError("Particle provider or emitter extent changed")
    if hashlib.sha256(text).hexdigest() != (
        "d5326b1891b8ac81c3becc8d69d8d9b51181633c3e4fef15b61329bf16d581e1"
    ):
        raise ValueError("Compact particle provider or emitter text changed")
    encoded = json.dumps(relocations, sort_keys=True).encode()
    if hashlib.sha256(encoded).hexdigest() != (
        "a03c310832b12fbcd6f44e2f9b87f568ea685625b9bddfeb918a42f552dc5f1b"
    ):
        raise ValueError("Particle helper or literal relocations changed")
    for index, (hi, lo) in enumerate(BURST_PAIRS):
        if (relocations[hi] != [("R_MIPS_HI16", ".rodata")]
                or relocations[lo] != [("R_MIPS_LO16", ".rodata")]
                or text[hi + 2:hi + 4] != bytes(2)
                or int.from_bytes(text[lo + 2:lo + 4], "big") != index * 4):
            raise ValueError("Particle literal pair or addend changed")
    return {"function": NAME, "verified": True, "body_words": 105, "provider_words": 361,
                "literal_bytes": len(BURST_POOL), "discarded_zero_alignment_bytes": 0}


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


def verify(path):
    """Reject stale pool values, addends, code, ABI stub, or extra owner data."""
    path = Path(path)
    data = path.read_bytes()
    sections, chunk = _sections(data)
    pools = [(i, values) for i, name, values in sections if name == ".rodata"]
    if len(pools) != 1:
        raise ValueError("Expected exactly one compiler literal section")
    pool_index, pool = pools[0]
    if pool[1] != 1 or pool[2] != 2 or pool[5] not in (len(LITERAL), len(BURST_POOL)):
        raise ValueError("Expected allocated, non-writable literal pool")
    complete = pool[5] == len(BURST_POOL)
    if chunk(pool[4], pool[5]) != (BURST_POOL if complete else LITERAL):
        raise ValueError("Literal bits, order, or zero alignment changed")
    if any(s[1] in (4, 9) and s[7] == pool_index and s[5]
           for _, _, s in sections):
        raise ValueError("Literal pool cannot own relocations")
    if any(s[2] & 2 and s[5] and name not in (".text", ".rodata", ".reginfo")
           for _, name, s in sections):
        raise ValueError("Unexpected allocated owner data")

    if complete:
        return _verify_burst(*parse_object(path))
    manifest = json.loads((Path(__file__).parent / "experiments" / MANIFEST).read_bytes())
    text, functions, relocations = parse_object(path)
    expected_functions = manifest["raw_owner_functions"]
    if set(functions) != set(expected_functions) or set(functions) != {NAME, PROVIDER}:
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
    if pool_refs != {0x68: [("R_MIPS_HI16", ".rodata")],
                     0x9C: [("R_MIPS_LO16", ".rodata")]}:
        raise ValueError("Unexpected literal ownership or reference positions")
    return {"function": NAME, "verified": True, "body_words": 105,
                "literal_bytes": 4, "discarded_zero_alignment_bytes": 12,
                "literal_bits": "0x3C23D70A", "retail_symbol": "D_800A140C",
                "complete_owner_and_provider_ABI_stub_pinned": True,
                "provider_matching_credit": 0}


def bind_assembly(path):
    """Bind verified pool pairs to the corresponding retail literals."""
    report = verify(path)
    text, functions, original_refs = parse_object(path)
    refs = {at: list(rows) for at, rows in original_refs.items()}
    text = bytearray(text)
    if report.get("provider_words"):
        pairs = BURST_PAIRS
        address = 0x800A13F0
    else:
        base = functions[NAME]["value"]
        pairs = ((base + 0x68, base + 0x9C),)
        address = 0x800A140C
    for index, pair in enumerate(pairs):
        for at in pair:
            kind, _ = refs[at][0]
            refs[at] = [(kind, f"D_{address + index * 4:08X}")]
            text[at + 2:at + 4] = bytes(2)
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
    args = parser.parse_args()
    try:
        result = verify(args.object)
        if args.bind_assembly:
            args.bind_assembly.write_text(bind_assembly(args.object))
    except (ValueError, OSError) as error:
        parser.exit(1, "Emitter literal binding rejected: " + str(error) + "\n")
    print(json.dumps(result))
    return result


if __name__ == "__main__":
    main()
