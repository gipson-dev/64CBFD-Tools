"""Real GNU object/link checks for explicitly owned interior function labels."""
import csv
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pad_generated_object as pad


AS = shutil.which('mips-linux-gnu-as')
LD = shutil.which('mips-linux-gnu-ld')


class InternalLabelParsingTests(unittest.TestCase):
    def test_explicit_cli_mapping_and_invalid_declarations(self):
        self.assertEqual(pad.parse_internal_label_specs(['inner=outer+0x8']),
                         {'inner': ('outer', 8)})
        self.assertEqual(pad.parse_internal_label_specs(['inner=outer+008']),
                         {'inner': ('outer', 8)})
        for value in ('inner', 'inner=outer', 'inner=outer+0', 'inner=outer+3',
                      'inner=outer+-4', 'inner=inner+4', 'a;bad=outer+4'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                pad.parse_internal_label_specs([value])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            pad.parse_internal_label_specs(['inner=outer+8', 'inner=outer+8'])

    def test_original_boundaries_and_offsets_are_required(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / 'retail.s'
            text = ('glabel outer\n'
                    '/* 0000 15001000 00000000 */ nop\n'
                    '/* 0004 15001004 00000000 */ nop\n'
                    'glabel inner\n'
                    '/* 0008 15001008 00000000 */ nop\n'
                    '/* 000C 1500100C 00000000 */ nop\n'
                    'endlabel outer\n')
            file.write_text(text)
            before = pad.parse_retail_slice(file)
            after = pad.parse_retail_slice(file, {'inner': ('outer', 8)})
            self.assertEqual(before[2], {'outer': 0x15001000, 'inner': 0x15001008})
            self.assertEqual(after[2], {'outer': 0x15001000})
            self.assertEqual(after[3], {0x15001008: ['inner']})
            self.assertEqual(pad.parse_retail_slice(file), before)
            file.write_text(text.replace('endlabel outer', 'endlabel inner\nendlabel outer'))
            with self.assertRaisesRegex(ValueError, 'separate original boundary'):
                pad.parse_retail_slice(file, {'inner': ('outer', 8)})
            file.write_text(text)
            for mapping in ({'inner': ('outer', 4)}, {'absent': ('outer', 8)},
                            {'inner': ('outer', True)}, {'inner': ('outer', -4)},
                            {'inner': ('inner', 8)}, {'inner': 'outer'},
                            {'inner': ('outer', 8), 'outer': ('inner', 4)}):
                with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                    pad.parse_retail_slice(file, mapping)
            file.write_text(text.replace('endlabel outer', ''))
            with self.assertRaisesRegex(ValueError, 'boundary'):
                pad.parse_retail_slice(file, {'inner': ('outer', 8)})
            file.write_text(text.replace('glabel inner', 'endlabel outer\nglabel inner')
                           .rsplit('endlabel outer\n', 1)[0])
            with self.assertRaisesRegex(ValueError, 'outside'):
                pad.parse_retail_slice(file, {'inner': ('outer', 8)})


@unittest.skipUnless(AS and LD, 'MIPS GNU assembler and linker required')
class InternalLabelObjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='cbfd-internal-label-')
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.retail = self.directory / 'retail.s'
        words = (0x3C080000, 0x8D080000, 0x24420001, 0x08000000,
                 0, 0x03E00008, 0, 0)
        self.words = words
        lines = ['glabel outer']
        for index, word in enumerate(words):
            if index == 2:
                lines.append('glabel inner')
            lines.append(f'/* {index * 4:06X} {0x15001000 + index * 4:08X} '
                         f'{word:08X} */ .word 0x{word:08X}')
        lines.extend(('endlabel outer', 'glabel following',
                      '/* 000020 15001020 03E00008 */ jr $ra',
                      '/* 000024 15001024 00000000 */ nop',
                      'endlabel following'))
        self.retail.write_text('\n'.join(lines) + '\n')
        self.compact = self.assemble(self.source(words), 'compact')
        self.mapping = {'inner': ('outer', 8)}

    def source(self, words, define_inner=False, orphan=False):
        lines = ['.section .text,"ax"', '.set noat', '.set noreorder',
                 '.set gp=64', '.globl outer', '.type outer,@function', 'outer:']
        for index, word in enumerate(words):
            if index == 2 and define_inner:
                lines.extend(('.globl inner', '.type inner,@function', 'inner:',
                              '.size inner,0'))
            if index == 0:
                lines.append('.reloc ., R_MIPS_HI16, global_value')
            elif index == 1:
                lines.append('.reloc ., R_MIPS_LO16, global_value')
            elif index == 3 and len(words) > 3:
                lines.append('.reloc ., R_MIPS_26, inner')
            lines.append(f'.word 0x{word:08X}')
        lines.append('.size outer,.-outer')
        if orphan:
            lines.extend(('.globl inner', '.type inner,@function', 'inner:',
                          '.word 0x00001025', '.word 0x03E00008', '.word 0',
                          '.size inner,.-inner'))
        lines.extend(('.globl following', '.type following,@function', 'following:',
                      '.word 0x03E00008', '.word 0', '.size following,.-following'))
        return '\n'.join(lines) + '\n'

    def assemble(self, text, label):
        source = self.directory / (label + '.s')
        obj = source.with_suffix('.o')
        source.write_text(text)
        result = subprocess.run([AS, '-EB', '-mabi=32', '-march=vr4300',
                                 '-o', str(obj), str(source)], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stderr), (0, ''), result.stderr)
        return obj

    def emit(self, obj=None, **kwargs):
        return pad.emit_padded_assembly(obj or self.compact, self.retail,
                                       internal_labels=self.mapping, **kwargs)

    def symbols(self, obj):
        # Decode all ELF symbols, including the zero-sized exported label.
        data = obj.read_bytes()
        shoff, shsize, shnum, shstrndx = (struct.unpack_from('>I', data, 32)[0],
                                        *struct.unpack_from('>3H', data, 46))
        sections = [struct.unpack_from('>10I', data, shoff + shsize * i)
                    for i in range(shnum)]
        symtab = next(s for s in sections if s[1] == 2)
        string = sections[symtab[6]]
        strings = data[string[4]:string[4] + string[5]]
        out = {}
        for at in range(symtab[4], symtab[4] + symtab[5], symtab[9]):
            row = struct.unpack_from('>IIIBBH', data, at)
            name = strings[row[0]:strings.find(b'\0', row[0])].decode()
            if name:
                out[name] = row[1:]
        return out

    def test_fold_matches_independent_original_object_and_links(self):
        with self.assertRaisesRegex(ValueError, 'function mismatch'):
            pad.emit_padded_assembly(self.compact, self.retail)
        emitted = self.assemble(self.emit(), 'folded')
        reference = self.assemble(self.source(self.words, define_inner=True), 'reference')
        self.assertEqual(emitted.read_bytes(), reference.read_bytes())
        row = self.symbols(emitted)['inner']
        self.assertEqual(row[:3], (8, 0, 0x12))
        for index, low in enumerate((0x7FFC, 0x8000, 0xFFFC)):
            linked = []
            for label, obj in (('folded', emitted), ('reference', reference)):
                script = self.directory / f'{label}-{index}.ld'
                elf = script.with_suffix('.elf')
                script.write_text(f'global_value = 0x{0x11000000 + low:X};\n'
                                  'SECTIONS { .text 0x15001000 : { *(.text) } }\n')
                result = subprocess.run([LD, '-EB', '-m', 'elf32btsmip', '-T', str(script),
                                         '-e', 'outer', str(obj), '-o', str(elf)],
                                        capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stderr), (0, ''), result.stderr)
                self.assertEqual(self.symbols(elf)['inner'][:3], (0x15001008, 0, 0x12))
                linked.append(elf.read_bytes())
            self.assertEqual(linked[0], linked[1])

    def test_separate_compiled_body_is_rejected(self):
        obj = self.assemble(self.source(self.words[:2], orphan=True), 'orphan')
        with self.assertRaisesRegex(ValueError, 'separate compiled function bodies'):
            self.emit(obj)

    def test_label_in_zero_padding_is_exported(self):
        short = self.assemble(self.source(self.words[:2]), 'short')
        obj = self.assemble(self.emit(short), 'short-padded')
        self.assertEqual(self.symbols(obj)['inner'][:3], (8, 0, 0x12))
        data, functions, refs = pad.parse_object(obj)
        self.assertEqual(functions['outer']['size'], 8)
        self.assertEqual(functions['following']['value'], 32)
        self.assertEqual(data[8:32], bytes(24))

    def test_instruction_insertion_keeps_retail_label_offset(self):
        fields = ['filename', 'function', 'offset', 'expected', 'replacement',
                  'expected_relocations', 'replacement_relocations', 'insert_after',
                  'insert_after_relocations', 'omit']
        rules = self.directory / 'guards.csv'
        for mode in ('insert', 'omit'):
            with rules.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fields)
                writer.writeheader()
                row = dict(filename='fixture', function='outer', offset='0x0',
                           expected='0x3C080000', replacement='0x3C080000',
                           expected_relocations='R_MIPS_HI16:global_value',
                           replacement_relocations='R_MIPS_HI16:global_value')
                if mode == 'insert':
                    row.update(insert_after='0x00000000', insert_after_relocations='-')
                else:
                    row.update(omit='true')
                writer.writerow(row)
            # Give an inserted instruction its own spare retail word.
            primary = self.compact if mode == 'omit' else self.assemble(
                self.source(self.words[:-1]), 'insertion-source')
            obj = self.assemble(self.emit(primary, word_patches_path=rules,
                                          filename='fixture'), 'guarded-' + mode)
            self.assertEqual(self.symbols(obj)['inner'][:3], (8, 0, 0x12))
            data, functions, refs = pad.parse_object(obj)
            if mode == 'insert':
                self.assertEqual(int.from_bytes(data[8:12], 'big'), self.words[1])
            else:
                self.assertEqual(int.from_bytes(data[8:12], 'big'), self.words[3])

    def test_cli_and_bad_offset_fail_closed(self):
        tool = Path(pad.__file__)
        output = self.directory / 'cli.s'
        result = subprocess.run([sys.executable, str(tool), str(self.compact),
                                 str(self.retail), str(output), '--internal-label',
                                 'inner=outer+0x8'], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stderr), (0, ''))
        self.assertEqual(output.read_text(), self.emit())
        for value in ('inner=outer+4', 'inner=outer+3'):
            result = subprocess.run([sys.executable, str(tool), str(self.compact),
                                     str(self.retail), str(output), '--internal-label', value],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_text(), self.emit())


if __name__ == '__main__':
    unittest.main()
