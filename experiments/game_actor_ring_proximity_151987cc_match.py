"""Complete owner, literal binding and certified register/frame normalization."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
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
from tools import check_actor_ring_proximity_151987cc_pool as pool_guard
from tools.tests import game_actor_ring_proximity_151987cc_symbolic as prove_transfer
FN='func_151987CC';OWNER='generated_1C2C60'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 p=path.with_suffix('.assembled.s');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(p)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def symbols(refs):return {n:int(n.split('_',1)[1],16)for rows in refs.values()for _,n in rows}
def main():
 target_packet.prepare()
 fp=json.loads((B/'fingerprints.json').read_bytes())
 for n in fp['copies']:assert sha(B/n)==fp['inputs'][n],('Frozen',n)
 source=target_packet.MANIFEST['selected_source'];(O/'selected-source.c').write_text(source)
 before,bd=compile_owner(R,O,(B/'conker/src/game/generated_1C2C60.c').read_text(),'before-qualified');after,ad=compile_owner(R,O,source,'selected-owner');assert bd==ad==''
 assert same_functions(before,after,(FN,))==68
 text,fs,refs=pg.parse_object(after)
 manifest=dict(raw_text_sha256=hashlib.sha256(text).hexdigest(),raw_owner_functions={n:dict(value=f['value'],size=f['size'],sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest())for n,f in fs.items()},raw_text_relocations={str(k):[list(v)for v in rows]for k,rows in refs.items()})
 path=O/'pool-manifest.json'
 if path.exists():assert json.loads(path.read_bytes())==manifest
 else:path.write_text(json.dumps(manifest,indent=2)+'\n')
 assert pool_guard.verify(after)['verified'];bound=O/'selected-bound.o';assemble(pool_guard.bind_assembly(after),bound)
 assert same_functions(after,bound,(FN,))==68
 original='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'.size '+FN+',.-'+FN+'\n'
 truth_obj=O/'original-target.o';assemble(original,truth_obj);truth,tr=payload(truth_obj,FN);raw,rr=payload(bound,FN)
 assert len(raw)==len(truth)==432 and len(rr)==len(tr)==6
 assert hashlib.sha256(payload(after,FN)[0]).hexdigest()==target_packet.MANIFEST['raw_sha256']
 proof=prove_transfer.prove(*prove_transfer.programs());assert proof['unbounded_loop_iterations']
 rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,0x800a8adc,4)
 assert image[at:at+4]==rom[0x24d59c:0x24d5a0]==bytes.fromhex('451c4000')
 assert struct.pack('>108I',*bound_blob(truth,tr,symbols(tr)))==rom[0x1c5c7c:0x1c5e2c]
 head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));buffer=io.StringIO(newline='');writer=csv.DictWriter(buffer,fieldnames=fields,lineterminator='\n');changes=[]
 assert not any(row['function']==FN for row in csv.DictReader(io.StringIO(head.decode())))
 def spec(rows):return '|'.join(k+':'+n for k,n in rows)or'-'
 for i,(a,b)in enumerate(zip(struct.unpack('>108I',raw),struct.unpack('>108I',truth))):
  if a==b:continue
  changes.append(i)
  writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations=spec(rr.get(i*4,())),replacement_relocations=spec(tr.get(i*4,())),note='Certified leaf register roles, private-frame bijection and independent quiet reads',insert_after='',insert_after_relocations='',omit='false'))
 suffix=buffer.getvalue().encode();(O/'guard-additions.csv').write_bytes(suffix);(O/'selected-guards.csv').write_bytes(head+suffix);assert len(changes)==58
 where=O/'qualified-owner';where.mkdir(exist_ok=True);padders={}
 for mode,obj in(('before',before),('selected',bound)):
  for kind in('generic','generated'):
   guards=B/'conker/retail_word_patches.us.csv'if mode=='before'else O/'selected-guards.csv'
   emitted=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/1C2C60.s',filename=OWNER,word_patches_path=guards)
   path=where/(mode+'-'+kind+'.o');assemble(emitted,path)
   if mode=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1C2C60.c.o').read_bytes()
   else:
    assert payload(path,FN)==(truth,tr)and same_functions(path,where/('before-'+kind+'.o'),(FN,))==68
    assert normalized_pools(path)==normalized_pools(where/('before-'+kind+'.o'))
   padders[mode+'-'+kind]=sha(path)
 assert(where/'selected-generic.o').read_bytes()==(where/'selected-generated.o').read_bytes()
 q=dict(body_words=108,slot_words=108,raw_frame=80,retail_frame=96,text_word_guards=58,direct_bound_words=50,literal_relocation_bindings=2,external_bindings=6,raw_and_padded_neighbors=68,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,inductive_paths=proof['inductive_paths'],private_point_raw=56,private_point_retail=64,diagnostics=0,source_sha256=sha(O/'selected-source.c'),padded_sha256=sha(where/'selected-generic.o'),guards_sha256=sha(O/'selected-guards.csv'),raw_sha256=hashlib.sha256(payload(after,FN)[0]).hexdigest(),padder_hashes=padders,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
