"""Construct relocation-aware guards only after the semantic/ABI gates pass."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_category_flags_15039cc8_programs import programs, SYMBOLS
from tools.experiments.game_actor_category_flags_15039cc8_labels import restore
FN='func_15039CC8';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,obj):
 source=obj.with_suffix('.s');source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
 target_packet.prepare()
 assert json.loads((O/'guest.json').read_bytes())['executions']==7224
 proof=json.loads((O/'role-proof.json').read_bytes());assert proof['universally_quantified_edges']==119 and len(proof['effective_controls'])==7
 native=json.loads((O/'native.json').read_bytes());assert native['cases_per_profile']==2288 and len(native['effective_controls'])==12 and len(native['specific_ABI_controls'])==2
 assert json.loads((O/'faults.json').read_bytes())['access_fault_groups']==644
 assert json.loads((O/'layout-witness.json').read_bytes())['preexisting_fields']==323
 assert json.loads((O/'interface-audit.json').read_bytes())['both_complete_caller_padded_owners_identical_to_frozen']
 programs();text=(B/'conker/asm/64120.s').read_text();a=text.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=text.index('endlabel '+FN,a);body=text[a:z]
 (O/'original-function.s').write_text('glabel '+FN+'\n'+body+'endlabel '+FN+'\n')
 original=O/'independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'\n.size '+FN+',.-'+FN+'\n',original)
 raw,refs=payload(O/'selected-owner.o',FN);truth,desired=payload(original,FN);assert len(raw)==len(truth)==520
 assert b''.join(struct.pack('>I',w)for w in bound_blob(truth,desired,SYMBOLS))==(O/'original-function.bin').read_bytes()
 rawwords=struct.unpack('>130I',raw);targetwords=struct.unpack('>130I',truth);old=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(old.decode())));assert not any(r['function']==FN for r in existing)
 spec=lambda rr:';'.join(kind+':'+name for kind,name in rr)or'-';rows=[]
 for i,(w,t)in enumerate(zip(rawwords,targetwords)):
  before,after=refs.get(i*4,[]),desired.get(i*4,[])
  if w==t and before==after:continue
  rows.append(dict(filename='generated_64120',function=FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{t:08X}',expected_relocations=spec(before),replacement_relocations=spec(after),note='Normalize closed actor-channel and scan register roles and independent table-base LUI scheduling',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==26
 data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in old else'\n');writer.writerows(rows);manifest=O/'proposed-guards.csv';manifest.write_bytes(old+data.getvalue().encode());(O/'proposed-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
 before=O/'before-make/src/game/generated_64120.c.o.compact';selected=O/'selected-owner.o';assert same_functions(before,selected,(FN,))==18 and normalized_pools(before)==normalized_pools(selected)
 work=O/'pad-probe';work.mkdir(exist_ok=True);fingerprints={}
 for phase,obj,guards in [('before',before,B/'conker/retail_word_patches.us.csv'),('proposed',selected,manifest)]:
  for kind in('generic','generated'):
   text=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','generated_64120',word_patches_path=guards)if kind=='generic'else generated.emit_padded_assembly(obj,B/'conker/asm/64120.s',filename='generated_64120',word_patches_path=guards)
   if kind=='generic':text=restore(text,B/'conker/build/src/game/generated_64120.c.o')
   out=work/(phase+'-'+kind+'.o');assemble(text,out);fingerprints[phase+'-'+kind]=sha(out)
   if phase=='before':assert out.read_bytes()==(B/'conker/build/src/game/generated_64120.c.o').read_bytes()
   else:
    assert same_functions(work/('before-'+kind+'.o'),out,(FN,))==18
    d,rr=payload(out,FN);assert len(d)==520 and b''.join(struct.pack('>I',w)for w in bound_blob(d,rr,SYMBOLS))==(O/'original-function.bin').read_bytes()
  assert(work/(phase+'-generic.o')).read_bytes()==(work/(phase+'-generated.o')).read_bytes()
 controls=[]
 for label,key,change in [('stale-word','expected',lambda v:hex(int(v,0)^1)),('stale-binding','expected_relocations',lambda v:v.replace('D_80098050','D_80084380'))]:
  bad=[dict(r)for r in rows];index=next(i for i,r in enumerate(bad)if key=='expected'or'D_80098050'in r[key]);bad[index][key]=change(bad[index][key]);s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator='\n');w.writerows(bad);path=work/(label+'.csv');path.write_bytes(old+s.getvalue().encode())
  for kind in('generic','generated'):
   try:
    if kind=='generic':generic.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt','generated_64120',word_patches_path=path)
    else:generated.emit_padded_assembly(selected,B/'conker/asm/64120.s',filename='generated_64120',word_patches_path=path)
   except ValueError as error:assert'stale word patch'in str(error)or'stale relocations'in str(error);controls.append(dict(control=label,padder=kind,rejected=True))
   else:raise AssertionError(('Stale guard accepted',label,kind))
 q=dict(raw_words=130,retail_words=130,frame=0,guard_rows=26,relocation_guard_rows=sum(r['expected_relocations']!='-'for r in rows),binding_swap_word_offsets=[112,116],omissions=0,insertions=0,frame_guards=0,all18_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,both_complete_padders_identical=True,all49_exported_labels_preserved=True,both_before_owners_equal_frozen=True,both_after_bound_targets_equal_retail=True,guard_history_bytes_preserved=True,fingerprints=fingerprints,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'pad-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
