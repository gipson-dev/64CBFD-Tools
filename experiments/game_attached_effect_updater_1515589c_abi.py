"""Check original registry, ignored callback return and each helper's pinned ABI."""
import hashlib,json,struct
from tools.experiments import game_attached_effect_updater_1515589c_compile as r
from tools.experiments import game_attached_effect_updater_1515589c_packet as target_packet
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 q=json.loads((r.O/'abi-inputs.json').read_bytes());assert q['resource_type']==80 and q['ABI']=='void (AttachedEffect15155CFC *)'
 fp=json.loads((r.B/'fingerprints.json').read_bytes());rom=(r.R/'conker/conker.us.bin').read_bytes();elf=(r.B/'conker/build/conker.us.elf').read_bytes()
 for n in('conker/src/game_1944C0.c','conker/asm/data/22FF90.rodata.s','conker/include/structs.h','conker/include/functions.h'):
  assert sha(r.R/n)==fp['inputs'][n]
 assert struct.unpack_from('>I',rom,0x230FA8)[0]==struct.unpack_from('>I',elf,elf_slot_offset(elf,0x8008C4E8,4))[0]==0x1515589C
 assert json.loads((r.O/'caller-census.json').read_bytes())=={'direct_calls':[],'prepared_aligned_pointer_literal_offsets':['0x230fa8']}
 for row in q['helper_inputs']:assert sha(r.O/('original-'+row['function']+'.bin'))==row['SHA256']
 assert 'descriptor->unk0(node);'in(r.B/'conker/src/game_1944C0.c').read_text()
 q.update(source_installed=target_packet.installed(),matching_credit=0);(r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
