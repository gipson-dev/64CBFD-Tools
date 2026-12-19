"""Check both switch tables in the display-list validator/interpreter owner."""
from pathlib import Path
import json
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.check_display_list_interpreter_15040a78_pool import verify
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.pad_generated_object import ELF_HEADER, SECTION_HEADER, read_c_string


class DisplayListValidatorTests(unittest.TestCase):
    root = Path(__file__).resolve().parents[2] / 'conker'

    def test_retail_tables_and_validator(self):
        elf = (self.root / 'build/conker.us.elf').read_bytes()
        rom = (Path(__file__).resolve().parents[2] / 'conker/conker.us.bin').read_bytes()
        manifest = json.loads((self.root.parent / 'tools/experiments' /
            'game_display_list_interpreter_15040a78_pool_manifest.json').read_bytes())
        offsets = manifest['validator']['retail_offsets']
        self.assertEqual(len(offsets), 77)
        targets = [0x150403C8 + x for x in offsets]
        targets.extend(int(x, 16) for x in manifest['original_six_switch_targets'])
        expected = struct.pack('>83I', *targets)
        self.assertEqual(expected, rom[0x23D420:0x23D420 + len(expected)])
        for address, data in [(0x80098960, expected),
                              (0x150403C8, rom[0x6D878:0x6DBDC]),
                              (0x150408CC, rom[0x6DD7C:0x6DDA0])]:
            at = elf_slot_offset(elf, address, len(data))
            self.assertEqual(elf[at:at + len(data)], data, hex(address))

    def test_pool_guards(self):
        plan = subprocess.run(['make', '-Bn', 'build/src/game_6D800.c.o'],
                              cwd=self.root, capture_output=True, text=True, check=True)
        command, = [shlex.split(line) for line in plan.stdout.splitlines()
                    if line.startswith('../ido/ido5.3_recomp/cc ') and
                    line.endswith('src/game_6D800.c')]
        with tempfile.TemporaryDirectory(dir=self.root / 'build') as tmp:
            obj = Path(tmp) / 'validator.o'
            output = str(obj.relative_to(self.root))
            self.assertFalse(any(c.isspace() for c in output))
            command[command.index('-o') + 1] = output
            subprocess.run(command, cwd=self.root, capture_output=True, check=True)
            self.assertEqual(verify(obj, with_validator=True)['checked_switch_targets'], 83)
            with self.assertRaises(ValueError):
                verify(obj)
            data = obj.read_bytes()
            header = ELF_HEADER.unpack_from(data)
            sections = [SECTION_HEADER.unpack_from(data, header[6] + i * header[11])
                        for i in range(header[12])]
            strings = sections[header[13]]
            names = data[strings[4]:strings[4] + strings[5]]
            pool, = [s for s in sections if read_c_string(names, s[0]) == '.rodata']
            # Mutate the interpreter, first and last validator entries, and padding.
            for offset in (0, 24, 328, 332):
                changed = bytearray(data)
                changed[pool[4] + offset + 3] ^= 4
                obj.write_bytes(changed)
                with self.assertRaises(ValueError):
                    verify(obj, with_validator=True)
