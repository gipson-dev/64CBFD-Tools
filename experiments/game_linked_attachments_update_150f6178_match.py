"""Screen a proved closed CFG/private-slot normalization with three insertions."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';from tools.experiments import game_linked_attachments_update_150f6178_objects as objects
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(src)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
 target_packet.prepare()
 proof=json.loads((O/'cfg-proof.json').read_bytes());assert proof['structural_paths']==52 and len(proof['effective_controls'])==4
 for name,key in [('guest.json','normalized_literal_complete_states_equal'),('native.json','SDK32_layout'),('callers.json','complete_original_parent_execution')]:assert json.loads((O/name).read_bytes())[key]
 objects.original();raw,refs=objects.payload(O/'selected-owner.o',objects.FN);original,orefs=objects.payload(O/'original-function.o',objects.FN);a=list(struct.unpack('>102I',raw));b=list(struct.unpack('>105I',original));assert a[0]==b[0]==0x27bdff98 and a[99]==b[102]==0x27bd0068
 insert={74,75,78};rows=[];mapping=[];j=0;spec=lambda rs:';'.join(t+':'+n for t,n in rs)if rs else'-'
 for i,old in enumerate(a):
  before,after=refs.get(i*4,[]),orefs.get(j*4,[]);extra=b[j+1]if i in insert else None;extra_refs=orefs.get((j+1)*4,[])if extra is not None else[];mapping.append((i,j));new=b[j]
  if old!=new or before!=after or extra is not None:rows.append(dict(filename='generated_1228D0',function=objects.FN,offset=hex(i*4),expected=f'0x{old:08X}',replacement=f'0x{new:08X}',expected_relocations=spec(before),replacement_relocations=spec(after),note='Normalize proved linked-object CFG, register roles and private spill slot',insert_after=f'0x{extra:08X}'if extra is not None else'',insert_after_relocations=spec(extra_refs)if extra is not None else'',omit='false'))
  j+=1+(extra is not None)
 assert j==105 and len([r for r in rows if r['insert_after']])==3 and all(r['expected_relocations']==r['replacement_relocations']=='-'for r in rows)
 history=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(history.decode())));assert not any(r['function']==objects.FN for r in existing);data=io.StringIO(newline='');w=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in history else'\n');w.writerows(rows);guards=O/'selected-guards.csv';guards.write_bytes(history+data.getvalue().encode());assert guards.read_bytes().startswith(history)
 (O/'guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');(O/'guard-mapping.json').write_text(json.dumps(mapping,indent=2)+'\n');where=O/'pad-screen';where.mkdir(exist_ok=True);fingerprints={};before_raw=O/'before-make/src/game/generated_1228D0.c.o.compact'
 for phase,obj,csvfile in(('before',before_raw,B/'conker/retail_word_patches.us.csv'),('selected',O/'selected-owner.o',guards)):
  for kind in('generic','generated'):
   text=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','generated_1228D0',word_patches_path=csvfile)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/1228D0.s',filename='generated_1228D0',word_patches_path=csvfile)
   path=where/(phase+'-'+kind+'.o');assemble(text,path);fingerprints[phase+'-'+kind]=hashlib.sha256(path.read_bytes()).hexdigest()
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1228D0.c.o').read_bytes()
   else:assert same_functions(where/('before-'+kind+'.o'),path,(objects.FN,))==23 and objects.bound(path)==objects.bound(O/'original-function.o')
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes()
 assert normalized_pools(before_raw)==normalized_pools(O/'selected-owner.o')
 direct=sum(a[i]==b[j]and refs.get(i*4,[])==orefs.get(j*4,[])for i,j in mapping)
 q=dict(raw_words=102,body_words=105,retail_slot_words=105,alignment_words=0,frame=104,raw_direct_bound_mapped_words=direct,guards=len(rows),changed_relocation_guards=0,insertions=3,omissions=0,no_frame_word_guards=True,private_spill_pair=[24,28],guard_history_bytes_preserved=True,both_complete_before_padders_equal_frozen=True,both_complete_after_padders_equal=True,all23_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,all105_bound_body_words_exact=True,padded_fingerprints=fingerprints,production_acceptance_pending=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guard-padder.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
