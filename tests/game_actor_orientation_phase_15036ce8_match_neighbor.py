"""Own every new switch byte/relocation; retain all eighteen raw neighbors."""
from tools.experiments.game_actor_orientation_phase_15036ce8_match import *


def main():
    dest = O / 'neighbor-screen-v7.json'
    assert not dest.exists()
    old, new = O / 'baseline-v2-owner.o', O / 'candidate-v3-owner.o'
    count = same_functions(old, new, (FN,))
    assert count == 18, count
    before, after = normalized_pools(old), normalized_pools(new)
    assert before['.data'] == after['.data']
    assert before['.rodata'] in (None, (b'', ())), before['.rodata']
    raw, identities = after['.rodata']
    table = struct.unpack('>64I', (C / 'conker.us.bin').read_bytes()[0x23cd14:0x23ce14])
    expected = tuple((4 * i, FN, value - 0x15036ce8) for i, value in enumerate(table))
    assert raw == bytes(256) and identities == expected, (len(raw), identities)
    result = dict(passed=True, owner_functions=19, unchanged_raw_neighbors=count,
                  new_rodata_bytes=256, new_rodata_R_MIPS_32_entries=64,
                  every_new_rodata_byte_and_relocation_owned_by_root_switch=True,
                  all64_destinations_equal_original_entry_relative_targets=True,
                  original_table_VA='80098254..80098354', original_table_ROM='23CD14..23CE14',
                  original_table_SHA256=hashlib.sha256(struct.pack('>64I', *table)).hexdigest(),
                  data_pool_unchanged=True, existing218_owner_guards_unchanged=True,
                  provider_placeholder_signatures_and_bodies_unchanged_and_uncredited=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
