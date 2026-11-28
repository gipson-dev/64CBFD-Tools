"""Both whole-owner padders and actual GNU-linked original truth, with zero credit."""
from pathlib import Path
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_preset_pointer_selector_1519003c_match as prior
from tools.tests.game_owner_pool import normalized_pools
FN='func_15184150';OWNER='generated_1B1600';ENTRY=0x15184150;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def bound(path):
 raw,refs=prior.payload(path,FN);return prior.bound_blob(raw,refs,{n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr})
def normalized_bound(path):
 words=bound(path)
 for q in json.loads((O/'selected.json').read_bytes())['guards']:
  assert words[q['index']]==q['expected'];words[q['index']]=q['replacement']
 return words

def pad_main():
 row=json.loads((O/'selected.json').read_bytes());assert row['normalized_equal']and sha(O/'selected-source.c')==row['source_sha256'];args=json.loads((O/'before-qualified-actual-Make-command.json').read_bytes());before=R/'conker'/args[args.index('-o')+1];after=O/'selected-owner.o'
 assert normalized_pools(before)==normalized_pools(after)
 master=(B/'conker/asm/1B1600.s').read_text();body=master.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0];text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'+body+'endlabel '+FN+'\n.size '+FN+',.-'+FN+'\n';(O/'original-target.s').write_text(text);truth=O/'original-target.o';prior.assemble(text,truth);raw,refs=prior.payload(truth,FN)
 script=O/'original-linked.ld';elf=O/'original-linked.elf';script.write_text(f'SECTIONS {{ .text 0x{ENTRY:X} : SUBALIGN(4) {{ *(.text) }} }}\n');syms={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};p=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(truth)],capture_output=True,text=True);assert p.returncode==0,p.stderr
 blob=prior.sections(elf)['.text'][1];rom=(R/'conker/conker.us.bin').read_bytes();expected=list(struct.unpack_from('>134I',blob));assert blob[:536]==rom[0x1b1600:0x1b1818]and not any(blob[536:])and normalized_bound(after)==expected
 where=O/'pad-screen';where.mkdir(exist_ok=True);hashes={}
 for phase,obj in(('before',before),('selected',after)):
  for kind in('generic','generated'):
   kwargs=dict(word_patches_path=(B/'conker/retail_word_patches.us.csv')if phase=='before'else(O/'selected-guards.csv'))
   if kind=='generic':text=prior.pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,**kwargs);text=prior.restore_labels(text,B/'conker/asm/1B1600.s')
   else:text=prior.pg.emit_padded_assembly(obj,B/'conker/asm/1B1600.s',filename=OWNER,**kwargs)
   path=where/(phase+'-'+kind+'.o');prior.assemble(text,path);hashes[phase+'-'+kind]=sha(path)
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1B1600.c.o').read_bytes()
   else:assert prior.same_functions(path,where/('before-'+kind+'.o'),(FN,))==31 and bound(path)==expected
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes()
 q=dict(body_words=134,slot_words=134,frame=64,alignment_words=0,direct_bound_words=132,new_guards=2,external_binding_positions=len(refs),raw_and_padded_neighbors=31,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,compiler_pools_unchanged=True,raw_sha256=hashlib.sha256(prior.payload(after,FN)[0]).hexdigest(),padded_sha256=hashes['selected-generated'],source_sha256=sha(O/'selected-source.c'),padder_hashes=hashes,source_installed=target_packet.installed(),matching_credit=0,goal_status='active');(O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)


import shlex,shutil
def compile_owner(root,out,source,name,flags=('-O2','-g3','-Wo,-loopunroll,0')):
 # This owner's -Wo flag belongs to IDO, not asm_processor's argument parser.
 # Replay the actual Make compiler command so the production profile is exact.
 c=root/'conker';src=out/(name+'.c');src.write_text(source);shadow=out/(name+'-make');target=shadow/'src/game/generated_1B1600.c.o';target.parent.mkdir(parents=True,exist_ok=True)
 p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(c).as_posix(),target.relative_to(c).as_posix()],cwd=c,capture_output=True,text=True);assert p.returncode==0,p.stderr
 commands=[shlex.split(line)for line in p.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];cc=[args for args in commands if args[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1 and all(flag in cc[0]for flag in flags)
 args=[src.relative_to(c).as_posix()if a=='src/game/generated_1B1600.c'else a for a in cc[0]];q=subprocess.run(args,cwd=c,capture_output=True,text=True);diag=q.stdout+q.stderr;(out/(name+'-diagnostics.txt')).write_text(diag);(out/(name+'-actual-Make-command.json')).write_text(json.dumps(args,indent=2)+'\n');assert q.returncode==0,diag
 return c/args[args.index('-o')+1],diag

from tools.experiments.game_remaining_donor_candidates import function_span
pg=prior.pg;pc=prior.pc;assemble=prior.assemble;named=prior.named;section_file_offset=prior.section_file_offset
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];assert hashlib.sha256(source.encode()).hexdigest()==json.loads((O/'selected.json').read_bytes())['source_sha256']
 before,bd=compile_owner(R,O,(B/'conker/src/game/generated_1B1600.c').read_text(),'before-qualified')
 after,ad=compile_owner(R,O,source,'selected-qualified');assert not bd and not ad
 assert prior.same_functions(before,after,(FN,))==31 and normalized_pools(before)==normalized_pools(after)
 shutil.copyfile(after,O/'selected-owner.o');pad_main();return json.loads((O/'pad-screen.json').read_bytes())
if __name__=='__main__':main()
