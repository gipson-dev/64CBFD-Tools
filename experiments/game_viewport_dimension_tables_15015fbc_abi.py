"""One actual Init call, ignored integer return and unchanged owner neighbor/table."""
import hashlib,json,re,struct
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 info=json.loads((r.O/'caller-source-input.json').read_bytes());source=(r.O/'original-caller-source.c').read_bytes();assert hashlib.sha256(source).hexdigest()==info['SHA256']==hashlib.sha256((r.R/info['input']).read_bytes()).hexdigest();text=source.decode();assert 'void func_100039C0(void)'in text and 'func_15015FBC(D_800BE620, D_800BE624);'in text
 rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];elf=(r.B/'conker/build/conker.us.elf').read_bytes();blob=(r.O/'original-caller-func_100039C0.bin').read_bytes();assert len(blob)==268 and blob==rom[0x39c0:0x3acc];at=elf_slot_offset(elf,0x100039c0,268);assert elf[at:at+268]==blob
 jal=0x0d4057ef;hits=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==jal];assert hits==[0x3a68]and not[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==0x15015fbc]
 words=struct.unpack('>67I',blob);start=(0x3a68-0x39c0)//4;assert words[start+1]==0x8c84e620
 # Before the next helper JAL, no instruction observes the target's V0 result.
 tail=[]
 for w in words[start+2:]:
  if w>>26==3:break
  tail.append(w)
  op,rs,rt=w>>26,w>>21&31,w>>16&31
  reads=[]if op==15 else[rs]if op in(9,35)else[rs,rt]if op in(4,5)else[rs,rt]if op==0 else None
  assert reads is not None and 2 not in reads,('Result use before next helper',hex(w))
 else:raise AssertionError('Next helper was not found')
 current=(r.O/'selected-source.c').read_text();before=(r.O/'before-source.c').read_text();pattern=r'void func_15015F40\([^;{}]*\)\s*\{.*?\n\}'
 assert re.search(pattern,current,re.S)[0]==re.search(pattern,before,re.S)[0]and 's32 func_15015FBC(s32 width, s32 height)'in current and 'Generated placeholder declarations'not in current and '// s32 func_15015FBC'not in current
 q=dict(function=r.FN,signature='s32 (s32 width,s32 height)',existing_C89_int_call_compatible_with_two_promoted_int_parameters=True,complete_original_Init_caller_equals_committed_production=True,caller_words=67,call_offset='0x3a68',actual_delay_slot_loads_width_from_D_800BE620=True,caller_result_unused_before_next_helper=True,one_direct_call_and_no_pointer_literals=True,original_neighbor_C_body_unchanged=True,obsolete_target_stub_prototype_and_commented_decomp_removed=True,caller_source_or_object_repair_required=False,source_installed=False,matching_credit=0)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
