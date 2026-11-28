"""Complete-owner, dual-padder and register-only guard qualification."""
from pathlib import Path
from tools.experiments import game_material_tile_transition_150d83d8_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
compile_owner=target_packet.compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.tests.test_game_record_constructor_match import elf_slot_offset
from tools.tests import game_material_tile_transition_150d83d8_symbolic as prove_transfer
FN='func_150D83D8';OWNER='generated_105760'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 p=path.with_suffix('.assembled.s');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(p)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def symbols(refs):return{n:int(n.split('_',1)[1],16)for rows in refs.values()for _,n in rows}
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source']
 (O/'selected-source.c').write_text(source)
 before,bd=compile_owner(R,O,(B/'conker/src/game/generated_105760.c').read_text(),'before-qualified')
 after,ad=compile_owner(R,O,source,'selected-owner');assert bd==ad==''
 assert same_functions(before,after,(FN,))==8
 assert hashlib.sha256(payload(after,FN)[0]).hexdigest()==target_packet.MANIFEST['raw_sha256']
 assert normalized_pools(before)==normalized_pools(after)
 assembly=(B/'conker/asm/105760.s').read_text();body=assembly.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 (O/'original-target.s').write_text('glabel '+FN+'\n'+body+'endlabel '+FN+'\n')
 original='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'.size '+FN+',.-'+FN+'\n'
 truth_obj=O/'original-target.o';assemble(original,truth_obj);truth,tr=payload(truth_obj,FN);raw,rr=payload(after,FN)
 assert len(raw)==len(truth)==440 and rr==tr and len(rr)==8
 rawwords=bound_blob(raw,rr,symbols(rr));truthwords=bound_blob(truth,tr,symbols(tr));rom=(R/'conker/conker.us.bin').read_bytes()
 assert struct.pack('>110I',*truthwords)==rom[0x105888:0x105a40]
 proof=prove_transfer.prove(rawwords,truthwords);assert proof['inductive_paths']==16
 image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,0x800a0b14,4)
 assert image[at:at+4]==rom[0x2455d4:0x2455d8]==bytes.fromhex('3c23d70a')
 head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));buffer=io.StringIO(newline='');writer=csv.DictWriter(buffer,fieldnames=fields,lineterminator='\n');changes=[]
 assert not any(row['function']==FN for row in csv.DictReader(io.StringIO(head.decode())))
 def spec(rows):return'|'.join(k+':'+n for k,n in rows)or'-'
 for i,(a,b)in enumerate(zip(struct.unpack('>110I',raw),struct.unpack('>110I',truth))):
  if a==b:continue
  changes.append(i);writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations=spec(rr.get(i*4,())),replacement_relocations=spec(tr.get(i*4,())),note='Certified closed temporary-register allocation cycles; exact access and FP order',insert_after='',insert_after_relocations='',omit='false'))
 suffix=buffer.getvalue().encode();(O/'guard-additions.csv').write_bytes(suffix);(O/'selected-guards.csv').write_bytes(head+suffix);assert len(changes)==16
 where=O/'qualified-owner';where.mkdir(exist_ok=True);hashes={}
 for mode,obj in(('before',before),('selected',after)):
  for kind in('generic','generated'):
   guards=B/'conker/retail_word_patches.us.csv'if mode=='before'else O/'selected-guards.csv'
   emitted=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/105760.s',filename=OWNER,word_patches_path=guards)
   path=where/(mode+'-'+kind+'.o');assemble(emitted,path)
   if mode=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_105760.c.o').read_bytes()
   else:
    assert payload(path,FN)==(truth,tr)and same_functions(path,where/('before-'+kind+'.o'),(FN,))==8
    assert normalized_pools(path)==normalized_pools(where/('before-'+kind+'.o'))
   hashes[mode+'-'+kind]=sha(path)
 assert(where/'selected-generic.o').read_bytes()==(where/'selected-generated.o').read_bytes()
 q=dict(body_words=110,slot_words=110,alignment_words=0,frame=0,text_word_guards=16,direct_bound_words=94,
  external_bindings=8,raw_and_padded_neighbors=8,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,
  compiler_pools_unchanged=True,coefficient_bits='3c23d70a',inductive_paths=16,diagnostics=0,
  source_sha256=sha(O/'selected-source.c'),padded_sha256=sha(where/'selected-generic.o'),guards_sha256=sha(O/'selected-guards.csv'),
  padder_hashes=hashes,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
