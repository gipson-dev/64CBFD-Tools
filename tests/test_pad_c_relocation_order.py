"""Check HI16/LO16 pairing when adjacent addends straddle signed low bits."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from tools.experiments.game_path_heading_turn_roles import bound_blob

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pad_c_object import emit_padded_assembly
from pad_generated_object import emit_padded_assembly as emit_slice, parse_object


class RelocationOrderTests(unittest.TestCase):
    def test_array_end_and_base(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def assemble(name, source):
                path = root / (name + '.o')
                subprocess.run(['mips-linux-gnu-as', '-EB', '-march=vr4300',
                                '-o', path, '-'], input=source, check=True, text=True)
                return path

            layout = root / 'layout.csv'
            layout.write_text('section,filename,function,address,end\n'
                              'game,example,load,0x15000000,0x15000010\n')
            original = assemble('original', """
.text
.globl load
.type load, @function
load:
.reloc .+4, R_MIPS_HI16, table
.reloc .+8, R_MIPS_LO16, table
.reloc ., R_MIPS_HI16, table
.reloc .+12, R_MIPS_LO16, table
.word 0x3C020000, 0x3C030000, 0x24630000, 0x2442000C
.size load, .-load
""")
            with self.assertRaisesRegex(ValueError, 'unknown relocation-order'):
                emit_padded_assembly(original, layout, 'example', preserve_relocation_order=['typo'])
            source = emit_padded_assembly(original, layout, 'example',
                                          preserve_relocation_order=['load'])
            padded = assemble('padded', source)
            retail = root / 'slice.s'
            retail.write_text('glabel load\n' + ''.join(
                f'/* {i:06X} {0x15000000+i:08X} 00000000 */ nop\n' for i in range(0, 16, 4)))
            with self.assertRaisesRegex(ValueError, 'unknown relocation-order'):
                emit_slice(original, retail, preserve_relocation_order=['typo'])
            generated = assemble('generated', emit_slice(
                original, retail, preserve_relocation_order=['load']))
            self.assertEqual(list(parse_object(generated)[2]), [4, 8, 0, 12])
            text, _, refs = parse_object(padded)
            self.assertEqual(list(refs), [4, 8, 0, 12])
            for base in (0x1000, 0x7FFC, 0x8000, 0xFFFC):
                expected = [0x3C020000 + ((base+12+0x8000) >> 16),
                            0x3C030000 + ((base+0x8000) >> 16),
                            0x24630000 | base, 0x24420000 | ((base+12) & 0xFFFF)]
                self.assertEqual(bound_blob(text, refs, {'table': base}, elf_order=True), expected)
                for obj in (original, padded, generated):
                    linked = root / 'linked'
                    subprocess.run(['mips-linux-gnu-ld', '-Ttext', '0x15000000',
                                    '-e', 'load', '--defsym=table='+hex(base),
                                    '-o', linked, obj], check=True)
                    subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary',
                                                   '-j', '.text', linked, root / 'out.bin'], check=True)
                    raw = (root / 'out.bin').read_bytes()
                    self.assertEqual(struct.unpack('>4I', raw), tuple(expected))
