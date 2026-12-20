"""Isolated Make and link check for the unguarded actor dimensions draft."""
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import test_game_dimension_switch_1507c3e0_study as study
from tools.tests.game_private_owner_link import PrivateOwnerLink


class DimensionLink(PrivateOwnerLink, unittest.TestCase):
    study = study
    entry = study.ENTRY
    neighbors = 4
    slot_size = 1280
    old_size = 1240
    body_size = 1268
    body_hash = study.BOUND_HASH
    make_args = ('RETAIL_RODATA_SYMBOL=jtbl_8009B4A0_game',)
    recipe_marker = '--rodata-symbol jtbl_8009B4A0_game'

    def check_extra(self, linked):
        table = elf_slot_offset(linked, study.TABLE, 488)
        rom = (study.ROOT / 'conker/conker.us.bin').read_bytes()
        self.assertEqual(linked[table:table + 488], rom[study.ROM_TABLE:study.ROM_TABLE + 488])


class OutputBranchLink(DimensionLink):
    """Verify the alternate output layout against its own unguarded bytes."""

    body_hash = study.OUTPUT_HASH

    def proposed_source(self):
        return study.proposed(study.SOURCE.read_text(), study.output_candidate())
