"""Verify the compiler's angle scales before binding to the retail pool."""
import argparse
from pathlib import Path
import struct

if __package__:
    from .pad_generated_object import ELF_HEADER, SECTION_HEADER, parse_object, read_c_string
else:
    from pad_generated_object import ELF_HEADER, SECTION_HEADER, parse_object, read_c_string


def verify(path):
    data = Path(path).read_bytes()
    header = ELF_HEADER.unpack_from(data)
    if header[0][:6] != b'\x7fELF\x01\x02' or header[1:3] != (1, 8):
        raise ValueError('Expected a big-endian MIPS ELF32 object')
    sections = [SECTION_HEADER.unpack_from(data, header[6] + i * header[11])
                for i in range(header[12])]
    names = sections[header[13]]
    strings = data[names[4]:names[4] + names[5]]
    pool, = [s for s in sections if read_c_string(strings, s[0]) == '.rodata']
    expected = struct.pack('>ff', 1 / 90, 1 / 2700) * 4
    if (pool[1] != 1 or pool[2] & 3 != 2 or
            data[pool[4]:pool[4] + pool[5]] != expected):
        raise ValueError('Camera angle scale pool changed')
    text, functions, refs = parse_object(path)
    owner = functions['func_151287E0']
    # IDO emits four pairs. The second pair is unreferenced.
    bindings = {}
    for hi, lo, offset in ((134, 135, 0), (138, 144, 4), (145, 157, 16),
                           (158, 160, 20), (179, 180, 24), (185, 186, 28)):
        bindings[owner['value'] + 4 * hi] = ('R_MIPS_HI16', 0)
        bindings[owner['value'] + 4 * lo] = ('R_MIPS_LO16', offset)
    actual = {}
    for at, entries in refs.items():
        for kind, symbol in entries:
            if symbol == '.rodata':
                if len(entries) != 1:
                    raise ValueError('Overlapping camera pool relocations')
                actual[at] = (kind, struct.unpack_from('>H', text, at + 2)[0])
    if owner['size'] != 1228 or actual != bindings:
        raise ValueError('Camera angle scale references changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('object', type=Path)
    verify(parser.parse_args().object)
