import json,struct
from collections import deque
from tools.experiments import game_object_height_modes_1511dbc4_match as p
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob

def main():
 symbols = {name: row[1] for _, name, row, _ in symbol_rows(
     (p.B / 'conker/build/conker.us.elf').read_bytes()) if name}
 names = ['original-target.o', 'selected-owner.o', 'selected-generated.o', 'selected-generic.o']
 programs = [p.payload(p.O / name, p.FN) for name in names]
 assert all(program == programs[0] for program in programs)
 references = sorted({name for rows in programs[0][1].values() for kind, name in rows})
 rows = []
 for delta in (0, 0x7FF8, 0x8000, 0xFFF8):
     placement = dict(symbols)
     for name in references:
         placement[name] = (symbols[name] + delta) & 0xFFFFFFFF
     streams = [bound_blob(*program, placement) for program in programs]
     assert len(streams[0]) == 117 and all(stream == streams[0] for stream in streams)
     data = struct.pack('>117I', *streams[0])
     if not delta:
         assert data == (p.O / 'original-target.bin').read_bytes()
     rows.append(dict(binding_delta=hex(delta), all_four_bound_streams_identical=True,
                      original_ROM_equal=(delta == 0)))
 report = dict(function=p.FN, words=117, frame=40, raw_and_both_padded_streams_literal_equal=True,
               references=references, placements=rows, no_abstract_private_home_exclusion_needed=True,
               structural_instruction_identity_only=True, concrete_guest_native_and_GNU_links_pending=True,
               source_installed=False, matching_credit=0)
 (p.O / 'literal-identity-screen.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
 print(json.dumps(report), flush=True)
