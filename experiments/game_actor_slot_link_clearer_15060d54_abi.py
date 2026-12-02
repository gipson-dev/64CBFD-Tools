"""Check the original destroy caller and measured actor-table field/alias ABI."""
import hashlib,json,struct
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 q=json.loads((r.O/'caller-abi-inputs.json').read_bytes());fp=json.loads((r.B/'fingerprints.json').read_bytes());assert q['ABI']=='void (struct127 *)'and q['original_caller_words']==176 and q['production_caller_size']==16
 for n in('conker/include/structs.h','conker/include/functions.h','conker/include/variables.h','conker/asm/nonmatchings/game_83300/func_15060F28.s'):
  assert sha(r.R/n)==fp['inputs'][n]
 census=json.loads((r.O/'caller-census.json').read_bytes());assert census=={'direct_calls':[{'address':'0x150611a8','function':'func_15060F28','owner':'game_83300'}],'prepared_aligned_pointer_literal_offsets':[]}
 original=(r.O/'original-func_15060F28.bin').read_bytes();assert sha(r.O/'original-func_15060F28.bin')==q['original_caller_SHA256']
 assert struct.unpack_from('>4I',original,0x150611A8-0x15060F28)==(0x0D418355,0x02202025,0x0D4622B4,0x02202025)
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};base=syms['D_800CC2D0'];assert syms['D_800CC335']==base+101 and syms['D_800CC5FC']==base+812 and syms['D_800D121C']==base+25*812
 source=(r.O/'selected-source.c').read_text();assert source.count('void func_15060D54(struct127 *);')==1 and source.count('void func_15060D54(struct127 *removed)')==1
 q.update(actor_stride=812,link_offset=101,link_unsigned_byte=True,occupied_signed_word_offset=0,native_static_layout_assertions_verified=json.loads((r.O/'native-screen.json').read_bytes())['struct_stride_and_link_offset_static_assertions'],direct_calls=1,aligned_pointer_literals=0,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
