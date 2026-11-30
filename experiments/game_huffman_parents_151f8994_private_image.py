from tools.experiments import game_huffman_parents_151f8994_packet as target_packet
target_packet.prepare()
"""Independent original-ASM whole owner and zero-exclusion image prediction."""
from pathlib import Path
import hashlib,inspect,json,re,shutil,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.WORK;C=R/'conker';A=json.loads((O/'anchor.json').read_bytes());B=R/A['accepted_bank'];targets=json.loads((O/'objects.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
from tools.experiments import game_sequence_direction_1501fe68_match as q
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools import pad_generated_object as pg
from tools.check_game_data_layout import audit_layout

def main():
 target_packet.prepare()
 assert json.loads((O/'owner.json').read_bytes())['matching_credit']==0
 for n,d in A['inputs'].items():assert sha(R/n)==d,n
 names=tuple(t['function']for t in A['targets']);before_obj=R/targets['before'];candidate=R/targets['selected'];reference=O/'independent-original-owner.o'
 text=pg.emit_padded_assembly(before_obj,C/'asm/225D20.s',filename='generated_225D20',word_patches_path=O/'proposed-guards.csv')
 for fn in names:
  a=text.index('.globl '+fn+'\n');z=text.find('.globl ',a+1);assert z!=-1
  text=text[:a]+(O/(fn+'.s')).read_text()+'\n.size '+fn+',.-'+fn+'\n\n'+text[z:]
 for fn in names:text=text.replace('glabel '+fn,'\n.globl '+fn+'\n.type '+fn+', @function\n'+fn+':').replace('endlabel '+fn,'')
 assembly=O/'independent-original-owner.s';assembly.write_text(text)
 p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(reference),str(assembly)],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
 assert same_functions(reference,candidate)==6
 frozen=O/'frozen/conker/build';frozen.mkdir(parents=True,exist_ok=True)
 for name in ('conker.ld','conker.us.elf'):
  src=B/'conker/build'/name;dst=frozen/name
  if not dst.exists():shutil.copyfile(src,dst)
  assert sha(src)==sha(dst)==sha(C/'build'/name)
 q.root=q.p.root=R;q.out=q.p.out=O
 # Separate full links; the independent source replaces exactly the two old slots.
 ref=q.link({'game/generated_225D20':reference});refbytes=ref.read_bytes();(O/'independent-reference-image.elf').write_bytes(refbytes)
 elf=q.link({'game/generated_225D20':candidate});actual=elf.read_bytes();assert actual==refbytes
 old=(B/'conker/build/conker.us.elf').read_bytes();sizes={t['function']:t['body_words']*4 for t in A['targets']};source=inspect.getsource(q.strict_image);needle="sizes={'func_1501FE68':384,'func_1501F72C':28,'func_1501FFE8':28}";assert source.count(needle)==1
 scope=dict(q.strict_image.__globals__);exec(source.replace(needle,'sizes='+repr(sizes)),scope);image=scope['strict_image'](old,actual,{fn:(O/(fn+'.bin')).read_bytes()for fn in names});assert image['strict_exclusions']==0
 protected=audit_layout(elf,C);assert protected['exact']and protected['different_bytes']==0
 report=dict(image=image,independent_original_ASM_whole_image_equal=True,all_ELF_bytes_predicted=True,whole_image_exclusions=0,ELF_growth_bytes=len(actual)-len(old),only_target_extent_changes=sizes,all_other_definitions_and_loaded_bytes_preserved=True,protected_data=protected,ELF_sha256=sha(elf),source_installed=target_packet.installed(),matching_credit=0)
 assert report['ELF_growth_bytes']==0
 (O/'private-image.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
 return report
if __name__=='__main__':main()
