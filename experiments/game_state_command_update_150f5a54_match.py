"""Normalize the proved counter schedule/GPR roles; preserve the whole owner."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';from tools.experiments import game_state_command_update_150f5a54_objects as objects
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(src)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
 target_packet.prepare()
 proof=json.loads((O/'cfg-proof.json').read_bytes());assert proof['all104_CFG_reachable_words_proved']and proof['total_terminal_structural_cases']==82 and len(proof['effective_controls'])==6
 for name,key in [('guest-screen.json','original_and_raw_complete_memory_access_trace_FP_FCSR_HI_LO_equal'),('guest-fault-pre.json','complete_memory_trace_FP_FCSR_CC_HI_LO_fault_prefixes_equal'),('native.json','SDK32_layout'),('callers.json','all17_window_words_visited')]:assert json.loads((O/name).read_bytes())[key]
 assert len(json.loads((O/'native-ABI-negative.json').read_bytes())['effective_controls'])==2
 retail=objects.original();raw,refs=objects.payload(O/'selected-owner.o',objects.FN);a=list(struct.unpack('>109I',raw));assert not refs and a[0]==retail[0]==0x27bdffe8 and a[-1]==retail[-1]==0x27bd0018
 rows=[dict(filename='generated_1228D0',function=objects.FN,offset=hex(i*4),expected=f'0x{x:08X}',replacement=f'0x{y:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize proved counter initialization schedule and closed GPR allocation roles',insert_after='',insert_after_relocations='',omit='false')for i,(x,y)in enumerate(zip(a,retail))if x!=y]
 assert len(rows)==55 and not any(int(r['offset'],16)in(0,432)for r in rows)
 history=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(history.decode())));assert not any(r['function']==objects.FN for r in existing)
 data=io.StringIO(newline='');w=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in history else'\n');w.writerows(rows);guards=O/'selected-guards.csv';guards.write_bytes(history+data.getvalue().encode());assert guards.read_bytes().startswith(history)
 (O/'guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');where=O/'pad-screen';where.mkdir(exist_ok=True);fingerprints={};before_raw=O/'before-make/src/game/generated_1228D0.c.o.compact'
 for phase,obj,manifest in(('before',before_raw,B/'conker/retail_word_patches.us.csv'),('selected',O/'selected-owner.o',guards)):
  for kind in('generic','generated'):
   text=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','generated_1228D0',word_patches_path=manifest)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/1228D0.s',filename='generated_1228D0',word_patches_path=manifest)
   path=where/(phase+'-'+kind+'.o');assemble(text,path);fingerprints[phase+'-'+kind]=hashlib.sha256(path.read_bytes()).hexdigest()
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1228D0.c.o').read_bytes()
   else:assert same_functions(where/('before-'+kind+'.o'),path,(objects.FN,))==23 and objects.bound(path)==retail
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes()
 assert same_functions(before_raw,O/'selected-owner.o',(objects.FN,))==23 and normalized_pools(before_raw)==normalized_pools(O/'selected-owner.o')
 q=dict(raw_words=109,body_words=109,retail_slot_words=109,alignment_words=0,frame=24,raw_direct_same_index_words=54,guards=55,changed_relocation_guards=0,insertions=0,omissions=0,no_frame_word_guards=True,private_spill_slots_identical=True,guard_history_bytes_preserved=True,both_complete_before_padders_equal_frozen=True,both_complete_after_padders_equal=True,all23_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,all109_bound_body_words_exact=True,padded_fingerprints=fingerprints,production_acceptance_pending=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guard-padder.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
