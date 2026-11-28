"""Twelve closed boolean guards and both complete owner padders."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';from tools.experiments import game_effect_surface_dispatcher_150f695c_objects as objects
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def assemble(text,path):
 source=path.with_suffix('.s');source.write_text(text);p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(source)],cwd=R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
def main():
 target_packet.prepare()
 for name,key in(('native.json','SDK32_layout'),('guest.json','all103_words_executed'),('boolean-proof.json','complete_terminal_abstract_states_equal'),('callers.json','all_six_argument_words_and_delay_checked'),('interface-owners.json','all_complete_padded_objects_equal_frozen')):assert json.loads((O/name).read_bytes())[key]
 objects.original();raw,refs=objects.payload(O/'selected-owner.o',objects.FN);original,orefs=objects.payload(O/'original-function.o',objects.FN);assert len(raw)==len(original)==412
 rows=[];spec=lambda rs:';'.join(t+':'+n for t,n in rs)if rs else'-'
 for i,(a,b)in enumerate(zip(struct.unpack('>103I',raw),struct.unpack('>103I',original))):
  before,after=refs.get(i*4,[]),orefs.get(i*4,[])
  if a==b and before==after:continue
  rows.append(dict(filename='generated_1228D0',function=objects.FN,offset=hex(i*4),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(before),replacement_relocations=spec(after),note='Normalize optional-surface boolean register and branch layout',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==12 and all(r['expected_relocations']==r['replacement_relocations']=='-'for r in rows)
 history=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(history.decode())));assert not any(r['function']==objects.FN for r in existing)
 data=io.StringIO(newline='');w=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in history else'\n');w.writerows(rows);guards=O/'selected-guards.csv';guards.write_bytes(history+data.getvalue().encode());assert guards.read_bytes().startswith(history)
 (O/'guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');where=O/'pad-screen';where.mkdir(exist_ok=True);fingerprints={};before_raw=O/'before-make/src/game/generated_1228D0.c.o.compact'
 for phase,obj,csvfile in(('before',before_raw,B/'conker/retail_word_patches.us.csv'),('selected',O/'selected-owner.o',guards)):
  for kind in('generic','generated'):
   text=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','generated_1228D0',word_patches_path=csvfile)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/1228D0.s',filename='generated_1228D0',word_patches_path=csvfile)
   path=where/(phase+'-'+kind+'.o');assemble(text,path);fingerprints[phase+'-'+kind]=hashlib.sha256(path.read_bytes()).hexdigest()
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1228D0.c.o').read_bytes()
   else:assert same_functions(where/('before-'+kind+'.o'),path,(objects.FN,))==23 and objects.bound(path)==objects.bound(O/'original-function.o')
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes()
 assert normalized_pools(before_raw)==normalized_pools(O/'selected-owner.o')
 q=dict(body_words=103,retail_slot_words=105,alignment_words=2,frame=176,raw_direct_bound_words=91,guards=12,changed_relocation_guards=0,insertions=0,omissions=0,guard_history_bytes_preserved=True,both_complete_before_padders_equal_frozen=True,both_complete_after_padders_equal=True,all23_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,all103_bound_body_words_exact=True,padded_fingerprints=fingerprints,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guard-padder.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
