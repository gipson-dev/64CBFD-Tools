"""Check HI16/LO16 pairing when adjacent addends straddle signed low bits."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from tools.experiments.game_path_heading_turn_roles import bound_blob

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pad_c_object import emit_padded_assembly, join_slot_tail, retain_final_alignment
from pad_generated_object import emit_padded_assembly as emit_slice, parse_object, ordered_relocation_offsets


class RelocationOrderTests(unittest.TestCase):
    def test_ordered_schedule_edits(self):
        refs = {12: [('R_MIPS_HI16', 'a')], 20: [('R_MIPS_LO16', 'a')],
                32: [('R_MIPS_26', 'next')]}
        def check(offset, **changes):
            patch = dict(expected_relocations=[], replacement_relocations=[],
                         insert_after_relocations=[], omit=False, insert_after=None)
            patch.update(changes)
            return ordered_relocation_offsets('load', 8, 24, refs, {('load', offset): patch})

        self.assertEqual(check(0), {4: 4, 12: 12})
        self.assertEqual(check(0, omit=True), {4: 0, 12: 8})
        self.assertEqual(check(8, insert_after=0), {4: 4, 12: 16})
        check(16, insert_after=0)
        check(20, omit=True)
        for offset, changes in [(4, {}), (12, {}),
                                (16, dict(expected_relocations=refs[12])),
                                (16, dict(replacement_relocations=refs[12])),
                                (16, dict(insert_after=0, insert_after_relocations=refs[12]))]:
            with self.assertRaisesRegex(ValueError, 'ordered relocation'):
                check(offset, **changes)

    def test_moved_nop_preserves_out_of_order_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def assemble(name, source):
                path = root / (name + '.o')
                subprocess.run(['mips-linux-gnu-as', '-EB', '-march=vr4300',
                                '-o', path, '-'], input=source, check=True, text=True)
                return path

            original = assemble('raw', """
.text
.globl load
.type load, @function
load:
.reloc .+8, R_MIPS_HI16, table
.reloc .+12, R_MIPS_LO16, table
.reloc ., R_MIPS_HI16, table
.reloc .+20, R_MIPS_LO16, table
.word 0x3C020000, 0, 0x3C030000, 0x24630000, 0, 0x2442000C
.size load, .-load
""")
            layout = root / 'slice.s'
            layout.write_text('glabel load\n' + ''.join(
                f'/* {i:06X} {0x15000000+i:08X} 00000000 */ nop\n' for i in range(0, 24, 4)))
            patches = root / 'patches.csv'
            patches.write_text(
                'filename,function,offset,expected,replacement,expected_relocations,'
                'replacement_relocations,note,insert_after,insert_after_relocations,omit\n'
                'example,load,4,0,0,-,-,omit,,,true\n'
                'example,load,16,0,0,-,-,insert,0,-,false\n')
            result = assemble('fitted', emit_slice(
                original, layout, filename='example', word_patches_path=patches,
                preserve_relocation_order=['load']))
            data, _, refs = parse_object(result)
            self.assertEqual(list(refs), [4, 8, 0, 20])
            self.assertEqual(bound_blob(data[:24], refs, {'table': 0x7FFC}, elf_order=True),
                             [0x3C020001, 0x3C030000, 0x24637FFC, 0, 0, 0x24428008])

    def test_plain_bss_binding_preserves_instructions_and_addends(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def assemble(name, source):
                obj = root / (name + '.o')
                subprocess.run(['mips-linux-gnu-as', '-EB', '-march=vr4300',
                                '-o', obj, '-'], input=source, check=True, text=True)
                return obj

            source = """
.text
.set noreorder
.globl read_timer
.type read_timer, @function
read_timer:
    lui $2,%hi(timer+4)
    lw $2,%lo(timer+4)($2)
    jr $ra
    nop
.size read_timer, .-read_timer
.bss
.align 3
timer: .space 8
.globl fixture.bss
fixture.bss:
"""
            raw = assemble('raw', source)
            # GNU as leaves section symbols unnamed. IDO names the .bss
            # section symbol explicitly, so point it at the fixture name suffix.
            data = bytearray(raw.read_bytes())
            headers = struct.unpack_from('>I', data, 32)[0]
            sections = [struct.unpack_from('>10I', data, headers + 40*i)
                        for i in range(struct.unpack_from('>H', data, 48)[0])]
            symtab, = [h for h in sections if h[1] == 2]
            strings = sections[symtab[6]][4]
            bss, = [i for i, h in enumerate(sections) if h[1] == 8 and h[5]]
            entry, = [i for i in range(symtab[4], symtab[4]+symtab[5], symtab[9])
                      if data[i+12] == 3 and struct.unpack_from('>H', data, i+14)[0] == bss]
            struct.pack_into('>I', data, entry, data.index(b'.bss\0', strings) - strings)
            raw.write_bytes(data)
            layout = root / 'layout.csv'
            layout.write_text('section,filename,function,address,end\n'
                              'init,unit,read_timer,0x10001000,0x10001010\n')
            text, _, refs = parse_object(raw)
            self.assertEqual(refs[4], [('R_MIPS_LO16', '.bss')])
            result = emit_padded_assembly(raw, layout, 'unit', bss_symbol='clock_base')
            data, _, bound = parse_object(assemble('bound', result))
            self.assertEqual(data, text)
            self.assertEqual(bound, {0: [('R_MIPS_HI16', 'clock_base')],
                                     4: [('R_MIPS_LO16', 'clock_base')]})
            self.assertEqual(struct.unpack_from('>H', data, 6)[0], 4)
            with self.assertRaisesRegex(ValueError, 'section binding'):
                emit_padded_assembly(raw, layout, 'unit', bss_symbol='clock_base+4')
            empty = assemble('empty', source.split('.bss')[0])
            with self.assertRaisesRegex(ValueError, 'SHT_NOBITS'):
                emit_padded_assembly(empty, layout, 'unit', bss_symbol='clock_base')

    def test_final_alignment_uses_compiler_bytes(self):
        row = dict(name='last', address=0x15000004, end=0x15000010)
        symbol = dict(value=12, size=8)
        text = bytes(12) + bytes.fromhex('03e0000800000000') + bytes(12)
        result = retain_final_alignment(row, text, symbol, {12: []})
        self.assertEqual(result, dict(value=12, size=12))
        self.assertEqual(symbol['size'], 8)
        for layout, raw, refs in [
            (row, text[:20], {}),
            (row, text[:24], {}),
            (row, text + bytes(16), {}),
            (row, text[:20] + b'x' + text[21:], {}),
            (row, text, {20: [('R_MIPS_32', 'other')]}),
            (dict(row, end=0x15000014), text, {}),
            (dict(row, end=0x15000020), text, {}),
            (dict(row, address=0x15000008), text, {}),
        ]:
            with self.assertRaisesRegex(ValueError, 'invalid compiler alignment'):
                retain_final_alignment(layout, raw, symbol, refs)

    def test_final_alignment_is_opt_in_and_rejects_shifted_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'source.o'
            layout = root/'layout.csv'
            header = 'section,filename,function,address,end\n'
            layout.write_text(header + 'game,example,last,0x15000004,0x15000010\n')
            subprocess.run(['mips-linux-gnu-as', '-EB', '-march=vr4300', '-o', source, '-'],
                           input="""
.text
.set noreorder
.globl last
.type last, @function
last:
    jr $ra
     nop
.size last, .-last
.balign 16, 0
""", check=True, text=True)
            for opt, size in ((False, 8), (True, 12)):
                asm = emit_padded_assembly(source, layout, 'example', final_alignment=opt)
                result = root/'result.o'
                subprocess.run(['mips-linux-gnu-as', '-EB', '-march=vr4300', '-o', result, '-'],
                               input=asm, check=True, text=True)
                text, symbols, refs = parse_object(result)
                self.assertEqual(symbols['last']['size'], size)
                self.assertEqual(text, parse_object(source)[0])
                self.assertFalse(refs)
            layout.write_text(header + 'game,example,last,0x15000004,0x15000020\n')
            with self.assertRaisesRegex(ValueError, 'invalid compiler alignment'):
                emit_padded_assembly(source, layout, 'example', final_alignment=True)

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

    def test_distinct_literal_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def assemble(name, source):
                path = root / (name + '.o')
                subprocess.run(['mips-linux-gnu-as', '-EB', '-march=vr4300',
                                '-o', path, '-'], input=source, check=True, text=True)
                return path

            def unit(name):
                return assemble(name, f"""
.text
.globl {name}
.type {name}, @function
{name}:
.reloc ., R_MIPS_HI16, .rodata
.reloc .+4, R_MIPS_LO16, .rodata
.word 0x3C020000, 0x24420004, 0x03E00008, 0
.size {name}, .-{name}
""")

            primary, second = unit('first'), unit('second')
            layout = root / 'slice.s'
            layout.write_text(''.join(
                f'glabel {name}\n' + ''.join(
                    f'/* {i:06X} {0x15000000+i:08X} 00000000 */ nop\n'
                    for i in range(start, start+16, 4))
                for name, start in [('first', 0), ('second', 16)]))
            with self.assertRaisesRegex(ValueError, 'duplicate function'):
                emit_slice(primary, layout, literal_objects=[('pool', primary)])
            with self.assertRaisesRegex(ValueError, 'function mismatch'):
                emit_slice(primary, layout)
            output = assemble('both', emit_slice(
                primary, layout, rodata_symbol='first_pool',
                literal_objects=[('second_pool', second)]))
            text, _, refs = parse_object(output)
            self.assertEqual(refs[4], [('R_MIPS_LO16', 'first_pool')])
            self.assertEqual(refs[20], [('R_MIPS_LO16', 'second_pool')])
            self.assertEqual(text[:16], text[16:])
            with self.assertRaisesRegex(ValueError, 'expected one function'):
                emit_slice(primary, layout, literal_objects=[('pool', output)])
            table = root / 'layout.csv'
            table.write_text('section,filename,function,address,end\n'
                             'game,example,first,0x15000000,0x15000010\n'
                             'game,example,second,0x15000010,0x15000020\n')
            mixed = assemble('mixed', emit_padded_assembly(
                primary, table, 'example', rodata_symbol='first_pool',
                literal_objects=[('second_pool', second)]))
            self.assertEqual(parse_object(mixed), parse_object(output))
            with self.assertRaisesRegex(ValueError, 'duplicate function'):
                emit_padded_assembly(primary, table, 'example', literal_objects=[('pool', primary)])

    def test_contiguous_callback_slot(self):
        owner, tail = 'func_1506D2E8', 'func_1506D4EC'
        rows = [dict(name=owner, address=0x1506D2E8, end=0x1506D4F4)]
        pair = {owner: dict(section=4, value=100, size=516),
                tail: dict(section=4, value=616, size=8)}
        for changes in (dict(section=3), dict(value=620), dict(size=4)):
            invalid = {**pair, tail: dict(pair[tail], **changes)}
            with self.assertRaisesRegex(ValueError, 'boundary changed'):
                join_slot_tail(invalid, rows, owner, tail)
        with self.assertRaisesRegex(ValueError, 'invalid tail'):
            join_slot_tail(pair, rows + [dict(name=tail)], owner, tail)
        join_slot_tail(pair, rows, owner, tail)
        self.assertEqual(pair, {owner: dict(section=4, value=100, size=524)})
