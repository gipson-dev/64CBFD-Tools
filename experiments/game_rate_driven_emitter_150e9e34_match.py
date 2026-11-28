"""Exact emitter body, checked literal binding, explicit ABI-stub delta and padders."""
from pathlib import Path
from tools.experiments import game_rate_driven_emitter_150e9e34_packet as target_packet
import csv,hashlib,io,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools import check_rate_driven_emitter_150e9e34_pool as pool
compile_owner=target_packet.compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_actor_transform_position_match import diagnostic_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.tests.test_game_record_constructor_match import elf_slot_offset
FN='func_150E9E34';PROVIDER='func_150E9890';OWNER='generated_116D40';ENTRY=0x150e9e34
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 s=path.with_suffix('.assembled.s');s.write_text(text);p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(s)],capture_output=True,text=True);assert p.returncode==0,p.stderr
def symbols(refs):return{n:int(n.split('_',1)[1],16)for rows in refs.values()for _,n in rows}
def main():
 target_packet.prepare()
 fp=json.loads((B/'fingerprints.json').read_bytes())
 for n in fp['copies']:assert sha(B/n)==fp['inputs'][n],('Frozen',n)
 source=target_packet.MANIFEST['selected_source']
 (O/'selected-source.c').write_text(source)
 before,bd=compile_owner(R,O,(B/'conker/src/game/generated_116D40.c').read_text(),'before-qualified');after,ad=compile_owner(R,O,source,'selected-owner');assert not bd and not ad
 assert pool.verify(after)['verified'];assert hashlib.sha256(payload(after,FN)[0]).hexdigest()==target_packet.MANIFEST['raw_sha256']
 bound=O/'selected-bound.o';assemble(pool.bind_assembly(after),bound)
 before_provider=payload(before,PROVIDER);after_provider=payload(after,PROVIDER);assert len(before_provider[0])==12 and len(after_provider[0])==28 and before_provider[1]==after_provider[1]=={}
 assert payload(bound,PROVIDER)==after_provider and same_functions(after,bound,(FN,))==1
 original=(B/'conker/asm/116D40.s').read_text();original='glabel '+FN+'\n'+original.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]+'endlabel '+FN+'\n';(O/'original-target.s').write_text(original);original_obj=O/'original-target.o';assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+original+'\n.size '+FN+',.-'+FN+'\n',original_obj)
 target,refs=payload(bound,FN);truth,tr=payload(original_obj,FN);assert target==truth and refs==tr and len(target)==420 and len(refs)==12
 assert sha(R/'conker/conker.us.bin')==fp['inputs']['conker/conker.us.bin'];rom=(R/'conker/conker.us.bin').read_bytes();assert struct.pack('>105I',*bound_blob(target,refs,symbols(refs)))==rom[0x1172e4:0x117488]
 frozen_image=(B/'conker/build/conker.us.elf').read_bytes();literal=elf_slot_offset(frozen_image,0x800a140c,4)
 assert rom[0x245ecc:0x245ed0]==frozen_image[literal:literal+4]==bytes.fromhex('3c23d70a')
 assert not any(row['filename']==OWNER for row in csv.DictReader(io.StringIO((B/'conker/retail_word_patches.us.csv').read_text())))
 (O/'selected-guards.csv').write_bytes((B/'conker/retail_word_patches.us.csv').read_bytes());(O/'guard-additions.csv').write_bytes(b'')
 where=O/'qualified-owner';where.mkdir(exist_ok=True);padders={}
 for mode,obj in(('before',before),('selected',bound)):
  for kind in('generic','generated'):
   emitted=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/116D40.s',filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
   path=where/(mode+'-'+kind+'.o');assemble(emitted,path)
   if mode=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_116D40.c.o').read_bytes()
   else:
    assert payload(path,FN)==(truth,tr)and payload(path,PROVIDER)==after_provider
    assert normalized_pools(path)==normalized_pools(where/('before-'+kind+'.o'))
   padders[mode+'-'+kind]=sha(path)
 assert(where/'selected-generic.o').read_bytes()==(where/'selected-generated.o').read_bytes()
 q=dict(body_words=105,slot_words=107,alignment_words=2,frame=144,all105_instruction_words_direct_from_C=True,text_word_guards=0,literal_relocation_bindings=2,literal_bytes=4,zero_alignment_discarded=12,all12_bindings_equal_after_literal_binding=True,other_owner_functions=1,provider_ABI_only_stub_words_before=3,provider_ABI_only_stub_words_after=7,provider_matching_credit=0,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,other_owner_pools_unchanged=True,diagnostics=0,source_sha256=sha(O/'selected-source.c'),padded_sha256=sha(where/'selected-generic.o'),guards_sha256=sha(O/'selected-guards.csv'),padder_hashes=padders,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
