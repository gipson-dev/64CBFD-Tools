"""Closed92word layout guards and two complete owner padders, private only."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
from collections import defaultdict
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_resource_slot_initializer_1500ac14_objects as objects
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def assemble(text,path):
 asm=path.with_suffix('.s');asm.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(asm)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
 target_packet.prepare()
 for name,field in(('native.json','SDK32_layout'),('guest.json','all92_words_executed'),('division-proof.json','canonical_32bit_expression_identity'),('callers.json','complete_original_parent_executed'),('header-metadata-audit.json','all206_header_dependents_audited')):assert json.loads((O/name).read_bytes())[field]
 objects.original();raw,refs=objects.payload(O/'selected-owner.o',objects.FN);original,orefs=objects.payload(O/'original-function.o',objects.FN);assert len(raw)==len(original)==368
 rows=[];spec=lambda refs:';'.join(t+':'+n for t,n in refs)if refs else'-'
 for i,(a,b)in enumerate(zip(struct.unpack('>92I',raw),struct.unpack('>92I',original))):
  rr,ret=refs.get(i*4,[]),orefs.get(i*4,[])
  if a==b and rr==ret:continue
  rows.append(dict(filename='game_36680',function=objects.FN,offset=hex(i*4),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(rr),replacement_relocations=spec(ret),note='Normalize resource-slot initializer closed register and control-flow layout',insert_after='',insert_after_relocations='',omit='false'))
 before=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(before.decode())));assert not any(r['function']==objects.FN for r in existing)
 newline='\r\n'if b'\r\n'in before else'\n';s=io.StringIO(newline='');writer=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator=newline);writer.writerows(rows)
 guards=O/'selected-guards.csv';guards.write_bytes(before+s.getvalue().encode());assert guards.read_bytes().startswith(before)
 (O/'guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
 # The second padder consumes an explicit layout witness, not falsely claimed
 # original assembly for the already-C functions. Bounds come from the frozen
 # retail layout; actual original target ASM is separately GNU-linked to ROM.
 layout=pc.load_layout(B/'conker/retail_layout.us.txt','game_36680');witness=[]
 for row in layout:
  name=row['name'];start=row['address'];end=row['end'];witness.append('glabel '+name)
  witness.append('/* 0 %08X 00000000 */ .word 0'%start)
  if end-start>4:witness.append('/* 0 %08X 00000000 */ .word 0'%(end-4))
 witness_path=O/'owner-layout-witness.s';witness_path.write_text('\n'.join(witness)+'\n')
 where=O/'pad-screen';where.mkdir(exist_ok=True);fingerprints={}
 before_raw=O/'header-audit/game_36680/before/src/game_36680.c.o.compact'
 for phase,obj,csvfile in(('before',before_raw,B/'conker/retail_word_patches.us.csv'),('selected',O/'selected-owner.o',guards)):
  for kind in('generic','generated'):
   if kind=='generic':text=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','game_36680',word_patches_path=csvfile)
   else:text=pg.emit_padded_assembly(obj,witness_path,filename='game_36680',word_patches_path=csvfile)
   path=where/(phase+'-'+kind+'.o');assemble(text,path);fingerprints[phase+'-'+kind]=hashlib.sha256(path.read_bytes()).hexdigest()
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game_36680.c.o').read_bytes(),('Before full owner',kind)
   else:
    assert same_functions(where/('before-'+kind+'.o'),path,(objects.FN,))==81
    assert objects.bound(path)==objects.bound(O/'original-function.o')
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes(),('Padders disagree',phase)
 assert normalized_pools(before_raw)==normalized_pools(O/'selected-owner.o')
 q=dict(body_words=92,frame=104,guards=len(rows),relocation_changed_guard_positions=sum(r['expected_relocations']!=r['replacement_relocations']for r in rows),insertions=0,omissions=0,existing_guard_bytes_unchanged=True,both_before_padders_equal_frozen=True,both_after_padders_equal=True,all81_other_functions_unchanged=True,pools_unchanged=True,all92_bound_words_equal_original=True,second_padder_uses_explicit_layout_witness=True,original_target_independently_GNU_linked_to_ROM=True,padded_fingerprints=fingerprints,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guard-padder.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
