"""Complete semantic vertex updater, closed guards and both owner padders."""
from pathlib import Path
from tools.experiments import game_vertex_texture_offset_15062fc0_packet as target_packet
import csv,hashlib,io,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_vertex_texture_offset_15062fc0_control as register_proof
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
compile_owner=target_packet.compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_transform_position_match import diagnostic_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
FN='func_15062FC0';OWNER='game_83300';ENTRY=0x15062fc0
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 s=path.with_suffix('.s');s.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(s)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def symbols(refs):
 values={}
 for n in{n for v in refs.values()for _,n in v}:
  if n.startswith(('D_','func_')):values[n]=int(n.split('_',1)[1],16)
  elif n.startswith('.L'):values[n]=int(n[2:].split('_',1)[0],16)
  else:raise AssertionError(('Unexpected target binding',n))
 return values
def retail_reference():
 rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);rom=(R/'conker/conker.us.bin').read_bytes();jumps={};original_words=0
 for path in sorted((B/'conker/asm/nonmatchings/game_83300').glob('*.s')):
  for at,va,w in re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',path.read_text()):assert rom[int(at,16):int(at,16)+4]==bytes.fromhex(w),(path,at)
  _,_,_,labels=pg.parse_retail_slice(path)
  for at,names in labels.items():jumps.setdefault(at,set()).update(names)
 text=[]
 for row in rows:
  text.append('glabel '+row['name'])
  for at in range(row['address'],row['end'],4):
   for name in sorted(jumps.get(at,())):text.append('jlabel '+name)
   off=at-0x15000000+0x2d4b0;word=int.from_bytes(rom[off:off+4],'big');text.append(f'/* {off:X} {at:08X} {word:08X} */ .word 0x{word:08X}');original_words+=1
  text.append('endlabel '+row['name'])
 path=O/'original-owner-layout.s';path.write_text('\n'.join(text)+'\n');a,z,functions,labels=pg.parse_retail_slice(path);assert list(sorted(functions.items(),key=lambda v:v[1]))==[(r['name'],r['address'])for r in rows]
 return path,dict(layout_functions=len(rows),ROM_pinned_words=original_words,original_ASM_files=61,retained_jump_labels=sum(map(len,labels.values())))
def main():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();before,bd=compile_owner(R,O,(B/'conker/src/game_83300.c').read_text(),'before-qualified');obj,ad=compile_owner(R,O,source,'selected-owner')
 assert same_functions(before,obj,(FN,))==88 and normalized_pools(before)==normalized_pools(obj)and diagnostic_rows(bd)==diagnostic_rows(ad)
 (O/'before-qualified-diagnostics.txt').write_text(bd)
 original=(B/'conker/asm/nonmatchings/game_83300/func_15062FC0.s').read_text();assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+original+'\n.size '+FN+',.-'+FN+'\n',O/'original-target.o')
 raw,rr=payload(obj,FN);retail,tr=payload(O/'original-target.o',FN);assert len(raw)==len(retail)==424 and rr==tr and len(rr)==4
 syms=symbols(rr);a=bound_blob(raw,rr,syms);b=bound_blob(retail,tr,syms);assert struct.pack('>106I',*b)==(O/'original-target.bin').read_bytes();proof=register_proof.certify(a,b);(O/'register-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
 rw=struct.unpack('>106I',raw);tw=struct.unpack('>106I',retail);rows=[]
 tag=lambda rows:';'.join(k+':'+n for k,n in rows)if rows else'-'
 for i,(x,y)in enumerate(zip(a,b)):
  if x==y:continue
  off=i*4;reason='Normalize the closed vertex-bank temporary register roles'if off<0x74 else'Preserve retail commutative integer offset ADDU operand order'
  rows.append([OWNER,FN,f'0x{off:03X}',f'0x{rw[i]:08X}',f'0x{tw[i]:08X}',tag(rr.get(off,[])),tag(tr.get(off,[])),reason,'','','false'])
 assert len(rows)==21 and not any(row['function']==FN for row in csv.DictReader(io.StringIO((B/'conker/retail_word_patches.us.csv').read_text())))
 out=io.StringIO(newline='');writer=csv.writer(out,lineterminator='\n');writer.writerows(rows);base=(B/'conker/retail_word_patches.us.csv').read_bytes();(O/'guard-additions.csv').write_bytes(out.getvalue().encode());(O/'selected-guards.csv').write_bytes(base+out.getvalue().encode())
 layout,reference=retail_reference();where=O/'qualified-owner';where.mkdir(exist_ok=True);results={}
 for mode,path in [('before',before),('selected',obj)]:
  guard=B/'conker/retail_word_patches.us.csv'if mode=='before'else O/'selected-guards.csv'
  for kind in ['generic','generated']:
   try:
    text=pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard)if kind=='generic'else pg.emit_padded_assembly(path,layout,filename=OWNER,word_patches_path=guard)
    target=where/(mode+'-'+kind+'.o');assemble(text,target)
    if mode=='before':assert target.read_bytes()==(B/'conker/build/src/game_83300.c.o').read_bytes(),('Frozen object not reproduced',kind)
    else:assert payload(target,FN)==(retail,tr)and same_functions(where/('before-'+kind+'.o'),target,(FN,))==88 and normalized_pools(target)==normalized_pools(where/('before-'+kind+'.o'))
    results[mode+'-'+kind]=dict(pass_complete_owner=True,sha256=sha(target))
   except(ValueError,AssertionError)as error:
    results[mode+'-'+kind]=dict(pass_complete_owner=False,error=repr(error));(O/'padder-attempts.json').write_text(json.dumps(results,indent=2)+'\n');raise
 assert(where/'selected-generic.o').read_bytes()==(where/'selected-generated.o').read_bytes()
 q=dict(words=106,slot_words=106,frame=0,guard_count=21,temporary_GPR_words=20,integer_ADDU_operand_words=1,bindings=4,raw_neighbors=88,normalized_neighbors=88,raw_pools_unchanged=True,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,diagnostics_unchanged=True,existing_diagnostics=[dict(key=list(k),count=v)for k,v in diagnostic_rows(ad).items()],GLOBAL_ASM_count=source.count('#pragma GLOBAL_ASM'),reference=reference,source_sha256=sha(O/'selected-source.c'),padded_sha256=sha(where/'selected-generic.o'),guards_sha256=sha(O/'selected-guards.csv'),source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
