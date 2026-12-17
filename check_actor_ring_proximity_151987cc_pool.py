"""Verify the complete compact actor/ring owner before rebinding its float literals."""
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
EXPIRATION = "func_1519C9C4"
EXPANDED_POOL = bytes.fromhex("451C40003DCCCCCD3D4CCCCD00000000")
SPAWN = "func_15198110"
SPAWN_PROFILE = "proximity_expiration_and_spawn"
# IDO places the three segment constants after the existing three floats.
SPAWN_POOL = EXPANDED_POOL[:12] + bytes.fromhex(
    "46C46200 45D26800 3F4CCCCD 00000000 00000000"
)


def _bindings(expanded, spawn=False):
    # Offset of the HI16 instruction, pool byte offset and retail destination.
    yield NAME, 0x0C, 0, "D_800A8ADC"
    if expanded:
        yield EXPIRATION, 0x18, 4, "D_800A8AFC"
        yield EXPIRATION, 0x24, 8, "D_800A8B00"
    if spawn:
        yield SPAWN, 0xD0, 12, "D_800A8AB0"
        yield SPAWN, 0xD8, 16, "D_800A8AB4"
        yield SPAWN, 0x2F8, 20, "D_800A8AD8"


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
    manifest_path = (Path(owner_manifest) if owner_manifest is not None
                     else Path(__file__).parent / "experiments" / MANIFEST)
    manifest = json.loads(manifest_path.read_bytes())
    profile = manifest.get("literal_profile", "proximity")
    if profile not in ("proximity", "proximity_and_expiration", SPAWN_PROFILE):
        raise ValueError("Unknown literal profile")
    spawn = profile == SPAWN_PROFILE
    expanded = profile != "proximity"
    expected_pool = SPAWN_POOL if spawn else (EXPANDED_POOL if expanded else LITERAL)
    if pool[1] != 1 or pool[2] != 2 or pool[5] != len(expected_pool):
        raise ValueError("Unexpected size or attributes for the read-only literal pool")
    if chunk(pool[4], pool[5]) != expected_pool:
        raise ValueError("Literal bits, order, or zero alignment changed")
    if any(s[1] in (4, 9) and s[7] == pool_index and s[5]
           for _, _, s in sections):
        raise ValueError("Literal pool cannot own relocations")
    if any(s[2] & 2 and s[5] and name not in (".text", ".rodata", ".reginfo")
           for _, name, s in sections):
        raise ValueError("Unexpected allocated owner data")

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
    pool_refs = {at: rows for at, rows in relocations.items()
                 if any(name == ".rodata" for _, name in rows)}
    expected_refs = {}
    for name, offset, addend, _ in _bindings(expanded, spawn):
        at = functions[name]["value"] + offset
        expected_refs[at] = [("R_MIPS_HI16", ".rodata")]
        expected_refs[at + 4] = [("R_MIPS_LO16", ".rodata")]
        if (int.from_bytes(text[at + 2:at + 4], "big") or
                int.from_bytes(text[at + 6:at + 8], "big") != addend):
            raise ValueError("Unexpected literal relocation addend")
    if pool_refs != expected_refs:
        raise ValueError("Unexpected literal ownership or reference positions")
    if expanded:
        symbols = [b[3] for b in _bindings(True, spawn)]
        size = 4 * len(symbols)
        return dict(verified=True, literal_bytes=size,
                    discarded_zero_alignment_bytes=len(expected_pool) - size,
                    retail_symbols=symbols,
                    complete_owner_pinned=True)
    return dict(function=NAME, verified=True, body_words=108,
                literal_bytes=4, discarded_zero_alignment_bytes=12,
                literal_bits="0x451C4000", retail_symbol="D_800A8ADC",
                complete_owner_pinned=True)


def bind_assembly(path, owner_manifest=None):
    """Replace section-relative references with zero-addend retail symbols."""
    result = verify(path, owner_manifest)
    raw, functions, original_refs = parse_object(path)
    text = bytearray(raw)
    refs = {at: list(rows) for at, rows in original_refs.items()}
    for owner, offset, _, symbol in _bindings(result["literal_bytes"] >= 12,
                                              result["literal_bytes"] == 24):
        at = functions[owner]["value"] + offset
        for site in (at, at + 4):
            kind, _ = refs[site][0]
            refs[site] = [(kind, symbol)]
        # The destination already includes the compact pool's low addend.
        text[at + 6:at + 8] = b"\0\0"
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
